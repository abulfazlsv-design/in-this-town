"""Fem sekunder av den arkiverade dialogen, utan ändringar i Blender-filen."""

from pathlib import Path
from time import perf_counter
import argparse, json, os, re, shutil, subprocess as sp
from render_job import RENDERERS
from produce import finish, PRESETS, add_encoding_args

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "benchmarks/dialogue"
CLIP = ASSETS / "Dialogue-540p30.blend"


def measure(out, method, frames=150, encoder="x264", workers=0):
    if method not in RENDERERS:
        return legacy_measure(out, method, frames)
    if not 1 <= frames <= 150:
        raise ValueError(frames)
    out.mkdir(parents=True)
    shutil.copyfile(ASSETS / "dialogue.wav", out / "dialogue.wav")
    (out / "timing.json").write_text(json.dumps({"duration": frames / 30}))
    start = perf_counter()
    report = finish(CLIP, out, method, frames, PRESETS["preview"], encoder, workers)
    end = perf_counter()
    report.update(
        method=method,
        fps=30,
        size=[540, 960],
        pipeline="preview-v2",
        total_s=end - start,
        seconds_per_frame=(end - start) / frames,
        below_target=frames == 150 and (end - start) < 22.5,
    )
    text = json.dumps(report, indent=2)
    (out / "results.json").write_text(text + "\n")
    print(text)


def legacy_measure(out, method, frames):
    """Historic CPU profiles. Never eligible for automatic GPU selection."""
    out.mkdir(parents=True)
    raw = out / "frames"
    raw.mkdir()
    log = out / "render.log"
    result = {"method": method, "frames": frames, "size": [540, 960], "fps": 30}
    start = perf_counter()
    with log.open("w") as stream:
        sp.run(
            [
                "blender",
                "-b",
                str(CLIP),
                "--python-exit-code",
                "1",
                "-P",
                str(ROOT / "dialogue/render_tuning.py"),
                "-o",
                str(raw / "#####"),
                "-s",
                "1",
                "-e",
                str(frames),
                "-a",
                "--",
                method,
            ],
            env=dict(os.environ, MESA_SHADER_CACHE_DIR=str(ROOT / "local/mesa")),
            check=True,
            stdout=stream,
            stderr=sp.STDOUT,
        )
    result["blender_s"] = perf_counter() - start
    timings = [
        int(m) * 60 + float(s)
        for m, s in re.findall(r"Time: (\d+):([\d.]+) \(Saving", log.read_text())
    ]
    assert len(timings) == frames and len(list(raw.glob("*.png"))) == frames
    result["frame_s"] = timings
    path = out / "results.json"
    path.write_text(json.dumps(result, indent=2))
    t = perf_counter()
    if method == "fast60":
        from denoise import denoise

        raw = denoise(raw, 1, frames)
    result["oidn_s"] = perf_counter() - t if method == "fast60" else 0
    video = out / f"{method}.mp4"
    t = perf_counter()
    sp.run(
        [
            "ffmpeg",
            "-n",
            "-v",
            "error",
            "-framerate",
            "30",
            "-start_number",
            "1",
            "-i",
            str(raw / "%05d.png"),
            "-i",
            str(ASSETS / "dialogue.wav"),
            "-t",
            str(frames / 30),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            "eq=saturation=1.09,setsar=1,format=yuv420p",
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
            "15",
            "-movflags",
            "+faststart",
            str(video),
        ],
        check=True,
    )
    result["ffmpeg_s"] = perf_counter() - t
    result["total_s"] = perf_counter() - start
    result["seconds_per_frame"] = result["total_s"] / frames
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)]
        )
    )["streams"]
    v, a = streams
    assert (
        v["width"],
        v["height"],
        int(v["nb_frames"]),
        v["avg_frame_rate"],
        a["codec_type"],
    ) == (540, 960, frames, "30/1", "audio")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print({k: v for k, v in result.items() if k != "frame_s"}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("method", choices=(*RENDERERS, "eevee2", "eevee4", "fast60"))
    parser.add_argument("--frames", type=int, default=150)
    add_encoding_args(parser)
    args = parser.parse_args()
    if args.method not in RENDERERS and (args.workers or args.encoder):
        parser.error("Äldre profiler har fast kodning")
    if not 1 <= args.frames <= 150:
        parser.error("1–150 rutor")
    measure(
        args.out.resolve(),
        args.method,
        args.frames,
        args.encoder or "x264",
        args.workers or 0,
    )
