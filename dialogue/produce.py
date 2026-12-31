"""Lokal produktion från JSON. Ingen fjärrtjänst används."""

import argparse
from time import perf_counter
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from encoding import FILTER, ENCODERS, codec, pipe_filtered, verify, check_nvenc
from pathlib import Path
import json
import subprocess as sp
from math import ceil
from speech import prepare
import eli
from render_job import RENDERERS, from_benchmark, select_renderer, render

HERE = Path(__file__).parent.resolve()
PRESETS = json.loads((HERE / "presets.json").read_text())


def blender(file, *actions):
    sp.run(
        [
            "blender",
            "-b",
            "-Y",
            str(file),
            "--python-exit-code",
            "1",
            *map(str, actions),
        ],
        check=True,
    )


def encode(out, preset, encoder="x264", workers=0, producer=None):
    started = perf_counter()
    timing = dict(encoder=encoder, overlap=producer is not None, filter_workers=workers)
    fps = preset["fps"]
    data = json.loads((out / "timing.json").read_text())
    if data.get("visual_standard") != eli.STYLE:
        raise ValueError("Fel visuell standard")
    count = ceil(data["duration"] * fps - 1e-9)
    frames = out / "frames"
    for i in range(1, count + 1) if producer is None else ():
        png = frames / f"{i:05}.png"
        if not png.is_file():
            raise FileNotFoundError(png)
    path = out / "Dialogue.mp4"
    if path.exists():
        raise FileExistsError(path)
    if workers and preset.get("denoise") == "oidn":
        raise ValueError("OIDN använder en egen filterkedja")
    if preset.get("denoise") == "oidn":
        from denoise import denoise

        frames = denoise(frames, 1, count)
        noise_filter = ""
    else:
        noise_filter = "" if workers else FILTER + ","
    cmd = ["ffmpeg", "-nostdin", "-n", "-v", "error"]
    if workers:
        cmd += [
            "-f",
            "rawvideo",
            "-pixel_format",
            "yuv420p",
            "-video_size",
            f"{preset['width']}x{preset['height']}",
            "-framerate",
            str(fps),
            "-i",
            "pipe:0",
        ]
    else:
        cmd += [
            "-framerate",
            str(fps),
            "-start_number",
            "1",
            "-i",
            str(frames / "%05d.png"),
        ]
    cmd += ["-i", str(out / "dialogue.wav")]
    # Preserve the approved colors, with the verified NLMeans pass only.
    graph = f"[0:v]{noise_filter}null[base];"
    prev = "base"
    for n, meme in enumerate(data.get("memes", [])):
        src = Path(meme["file"])
        a, z = map(float, (meme["start"], meme["end"]))
        if not 0 <= a < z <= data["duration"]:
            raise ValueError("Ogiltiga bildtider")
        if not src.is_absolute() or src.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            raise ValueError("Använd PNG eller JPG")
        cmd += ["-protocol_whitelist", "file", "-i", str(src)]
        w = preset["width"] // 3
        graph += f"[{n + 2}:v]scale={w}:-2[image{n}];[{prev}][image{n}]overlay=(W-w)/2:H-h-H/14:enable='gte(t,{a})*lt(t,{z})'[v{n}];"
        prev = f"v{n}"
    graph += f"[{prev}]setsar=1,format=yuv420p[out]"
    partial = out / "Dialogue.partial.mp4"
    cmd += [
        "-filter_complex",
        graph,
        "-map",
        "[out]",
        "-map",
        "1:a",
        "-t",
        str(count / fps),
        "-af",
        "apad",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        *codec(encoder, preset["crf"]),
        *(
            [
                "-x264-params",
                "deblock=1,1:aq-mode=3:aq-strength=0.85:psy=0:no-dct-decimate=1",
                "-field_order",
                "progressive",
            ]
            if preset.get("smooth") and encoder == "x264"
            else []
        ),
        "-movflags",
        "+faststart",
        str(partial),
    ]
    t = perf_counter()
    if workers:
        timing.update(pipe_filtered(cmd, frames, count, preset, workers, producer))
    else:
        sp.run(cmd, check=True)
        timing["ffmpeg_wall_s"] = perf_counter() - t
    t = perf_counter()
    verify(partial, preset, count)
    timing["ffprobe_s"] = perf_counter() - t
    partial.rename(path)
    timing["encode_wall_s"] = perf_counter() - started
    (out / "encode.json").write_text(json.dumps(timing, indent=2) + "\n")
    print(path, count, "frames", timing)
    return timing


def finish(scene, out, renderer, count, preset, encoder, workers):
    if encoder == "nvenc":
        check_nvenc()
    start = perf_counter()
    if workers:
        cancel = Event()
        with ThreadPoolExecutor(max_workers=1) as pool:
            producer = pool.submit(render, scene, out, renderer, count, cancel)
            try:
                timing = encode(out, preset, encoder, workers, producer)
            finally:
                cancel.set()
            info = producer.result()
    else:
        info = render(scene, out, renderer, count)
        timing = encode(out, preset, encoder)
    duration = perf_counter() - start
    return dict(
        info,
        **timing,
        render_encode_s=duration,
        after_render_s=max(0.0, duration - info["blender_s"]),
    )


def add_encoding_args(parser):
    parser.add_argument("--encoder", choices=ENCODERS)
    parser.add_argument(
        "--workers",
        type=int,
        choices=range(9),
        help="0 sekventiellt, 1–8 parallella filter med överlapp",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--preset", choices=PRESETS, default="eli")
    parser.add_argument(
        "--stage", choices=("all", "prepare", "render", "encode"), default="all"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--renderer", choices=RENDERERS)
    group.add_argument("--benchmark", type=Path)
    add_encoding_args(parser)
    args = parser.parse_args()
    if args.benchmark and args.preset != "eli":
        parser.error("GPU-provet gäller endast Eli, 512 × 910 i 30 fps.")
    if args.benchmark and (args.encoder is not None or args.workers is not None):
        parser.error("Ett prestandaprov låser även kodare och filter.")
    requested = from_benchmark(args.benchmark) if args.benchmark else args.renderer
    if requested == "eevee" and args.preset not in ("preview", "eli"):
        parser.error("Eevee stöds endast för preview och eli.")
    config = json.loads(args.benchmark.read_text()) if args.benchmark else {}
    encoder = config.get("encoder", args.encoder)
    workers = config.get("filter_workers", args.workers)
    if workers and args.preset not in ("preview", "eli"):
        parser.error("Parallella filter är avsedda för preview och eli.")
    out = args.out.resolve()
    scene = out / "Dialogue.blend"
    if PRESETS[args.preset].get("denoise") == "oidn":
        from denoise import require_oidn

        require_oidn()
    if args.stage in ("prepare", "all"):
        if not sp.check_output(["blender", "--version"]).startswith(
            b"Blender 4.3.2"
        ) or not sp.check_output(["ffmpeg", "-version"]).startswith(
            b"ffmpeg version 7.1.5"
        ):
            parser.error("Använd Blender 4.3.2 och FFmpeg 7.1.5")
        result = prepare(args.script, out)
        for m in result.get("memes", []):
            base = args.script.resolve().parent
            src = (base / m["file"]).resolve(strict=True)
            if not src.is_relative_to(base):
                raise ValueError(src)
            m["file"] = str(src)
        result["visual_standard"] = eli.STYLE
        result["preset"] = args.preset
        result["renderer"] = requested or "cpu"
        result.update(encoder=encoder or "x264", filter_workers=workers or 0)
        (out / "timing.json").write_text(json.dumps(result, indent=2))
        blender(
            eli.rig_source(),
            "-P",
            HERE / "direct.py",
            "--",
            out,
            args.preset,
        )
        blender(scene, "-P", HERE / "check_sync.py")
        result["scene_sha256"] = eli.sha(scene)
        (out / "timing.json").write_text(json.dumps(result, indent=2))
    eli.check_scene_file(scene)
    saved = json.loads((out / "timing.json").read_text())
    if saved.get("preset", args.preset) != args.preset:
        parser.error("Använd samma profil som vid prepare.")
    renderer = select_renderer(saved, requested)
    for key, value in (("encoder", encoder), ("filter_workers", workers)):
        if value is not None and key in saved and saved[key] != value:
            parser.error("Använd samma kodning som vid prepare.")
    encoder = saved.get("encoder", encoder or "x264")
    workers = saved.get("filter_workers", workers or 0)
    if args.stage == "all":
        preset = PRESETS[args.preset]
        report = finish(
            scene,
            out,
            renderer,
            ceil(saved["duration"] * preset["fps"]),
            preset,
            encoder,
            workers,
        )
        (out / "results.json").write_text(json.dumps(report, indent=2) + "\n")
        return
    if args.stage == "render":
        render(
            scene, out, renderer, ceil(saved["duration"] * PRESETS[args.preset]["fps"])
        )
    if args.stage == "encode":
        if "renderer" in saved:
            metadata = json.loads((out / "render.json").read_text())
            if metadata["renderer"] != renderer:
                parser.error("Renderingen stämmer inte med vald profil.")
        encode(out, PRESETS[args.preset], encoder, workers)


if __name__ == "__main__":
    main()
