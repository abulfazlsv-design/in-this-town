"""Lokal produktion från JSON. Ingen fjärrtjänst används."""

import argparse
from pathlib import Path
import json
import subprocess as sp
from math import ceil
from speech import prepare, ROOT
from render_job import RENDERERS, from_benchmark, select_renderer, render

HERE = Path(__file__).parent.resolve()
PRESETS = json.loads((HERE / "presets.json").read_text())


def blender(file, *actions):
    sp.run(
        ["blender", "-b", str(file), "--python-exit-code", "1", *map(str, actions)],
        check=True,
    )


def encode(out, preset):
    fps = preset["fps"]
    data = json.loads((out / "timing.json").read_text())
    count = ceil(data["duration"] * fps)
    frames = out / "frames"
    for i in range(1, count + 1):
        png = frames / f"{i:05}.png"
        if not png.is_file():
            raise FileNotFoundError(png)
    path = out / "Dialogue.mp4"
    if path.exists():
        raise FileExistsError(path)
    if preset.get("denoise") == "oidn":
        from denoise import denoise

        frames = denoise(frames, 1, count)
        noise_filter = ""
    else:
        noise_filter = "nlmeans=s=6:p=5:r=11,"
    cmd = [
        "ffmpeg",
        "-n",
        "-v",
        "error",
        "-framerate",
        str(fps),
        "-start_number",
        "1",
        "-i",
        str(frames / "%05d.png"),
        "-i",
        str(out / "dialogue.wav"),
    ]
    # Matcha samma bildbehandling som School V2, inklusive manuella bildval.
    graph = f"[0:v]{noise_filter}eq=saturation=1.09[base];"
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
        graph += f"[{n+2}:v]scale={w}:-2[image{n}];[{prev}][image{n}]overlay=(W-w)/2:H-h-H/14:enable='gte(t,{a})*lt(t,{z})'[v{n}];"
        prev = f"v{n}"
    graph += f"[{prev}]setsar=1,format=yuv420p[out]"
    sp.run(
        cmd
        + [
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
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            str(preset["crf"]),
            "-movflags",
            "+faststart",
            str(path),
        ],
        check=True,
    )
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]
    video, audio = streams
    if (
        (
            video["width"],
            video["height"],
            int(video["nb_frames"]),
            video["avg_frame_rate"],
        )
        != (preset["width"], preset["height"], count, f"{fps}/1")
        or audio["codec_type"] != "audio"
        or abs(float(video["duration"]) - float(audio["duration"])) > 1 / fps
    ):
        raise RuntimeError("Kontrollera exportens längd, upplösning och spår.")
    print(path, count, "frames", video["duration"], "s")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--preset", choices=PRESETS, default="preview")
    parser.add_argument(
        "--stage", choices=("all", "prepare", "render", "encode"), default="all"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--renderer", choices=RENDERERS)
    group.add_argument("--benchmark", type=Path)
    args = parser.parse_args()
    if args.benchmark and args.preset != "preview":
        parser.error("GPU-provet gäller endast preview, 540 × 960 i 30 fps.")
    requested = from_benchmark(args.benchmark) if args.benchmark else args.renderer
    if requested == "eevee" and args.preset != "preview":
        parser.error("Eevee stöds endast för preview.")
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
        result["preset"] = args.preset
        result["renderer"] = requested or "cpu"
        (out / "timing.json").write_text(json.dumps(result, indent=2))
        blender(
            ROOT / "assets/Town-2.blend",
            "-P",
            HERE / "direct.py",
            "--",
            out,
            args.preset,
        )
        blender(scene, "-P", HERE / "check_sync.py")
    saved = json.loads((out / "timing.json").read_text())
    if saved.get("preset", args.preset) != args.preset:
        parser.error("Använd samma profil som vid prepare.")
    renderer = select_renderer(saved, requested)
    if args.stage in ("all", "render"):
        render(
            scene, out, renderer, ceil(saved["duration"] * PRESETS[args.preset]["fps"])
        )
    if args.stage in ("all", "encode"):
        if "renderer" in saved:
            metadata = json.loads((out / "render.json").read_text())
            if metadata["renderer"] != renderer:
                parser.error("Renderingen stämmer inte med vald profil.")
        encode(out, PRESETS[args.preset])


if __name__ == "__main__":
    main()
