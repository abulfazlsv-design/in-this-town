"""Offline smoke test for the actual installed production pipeline."""

import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from time import perf_counter

from PIL import Image, ImageStat


def run(*cmd):
    return sp.check_output(cmd, text=True, stderr=sp.STDOUT)


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main(root):
    versions = {}
    for program, flag, expected in [
        ("blender", "--version", "Blender 4.3.2"),
        ("ffmpeg", "-version", "ffmpeg version 7.1.5"),
        ("ffprobe", "-version", "ffprobe version 7.1.5"),
        ("rhubarb", "--version", "1.14.0"),
    ]:
        line = run(program, flag).strip().splitlines()[0]
        check(expected in line, line)
        versions[program] = line.split(" Copyright")[0]
    check(" flite " in run("ffmpeg", "-filters"), "FFmpeg saknar Flite")
    versions["flite"] = run("dpkg-query", "-W", "-f=${Version}", "flite")
    sample = root / "flite.wav"
    run("flite", "-t", "Hello", "-o", str(sample))
    check(sample.stat().st_size > 1000, "Flite genererade inget ljud")
    backends = run(
        "blender",
        "-b",
        "--python-exit-code",
        "1",
        "--python-expr",
        'import bpy; p=bpy.context.preferences.addons["cycles"].preferences; print([d[0] for d in p.get_device_types(bpy.context)])',
    )
    check("OPTIX" in backends and "CUDA" in backends, backends)
    script = root / "script.json"
    lines = json.loads(Path("dialogue/example.json").read_text())["lines"][:2]
    for line, words in zip(lines, ("Hey!", "What?")):
        line.pop("audio", None)
        line.update(text=words, pause=0.1, flite_test=True)
    script.write_text(json.dumps(dict(language="en", lines=lines)))
    out = root / "test"
    cmd = ["python3", "dialogue/produce.py", script, out, "--preset", "preview"]
    durations = {}
    for stage in ("prepare", "render", "encode"):
        start = perf_counter()
        sp.run(
            [*cmd, "--stage", stage]
            + (["--renderer", "cpu"] if stage == "prepare" else []),
            check=True,
        )
        durations[stage] = round(perf_counter() - start, 4)
    data = json.loads((out / "timing.json").read_text())
    info = json.loads((out / "render.json").read_text())
    check(info["device"] == "CPU" and info["engine"] == "CYCLES", info)
    counts = [sum(c["value"] != "X" for c in line["mouth"]) for line in data["lines"]]
    check(len(counts) == 2 and min(counts) > 0, counts)
    pngs = sorted((out / "frames").glob("*.png"))
    check(len(pngs) == info["frames"] > 5, "Bildrutor saknas")
    thumbnails = set()
    for path in pngs:
        with Image.open(path) as image:
            check(image.size == (540, 960), path)
            thumb = image.convert("L").resize((24, 40))
            check(ImageStat.Stat(thumb).stddev[0] > 10, path)
            thumbnails.add(thumb.tobytes())
    check(len(thumbnails) > 2, "Statisk sekvens")
    movie = out / "Dialogue.mp4"
    run("ffmpeg", "-v", "error", "-xerror", "-i", movie, "-f", "null", "-")
    # Verify the optimized filter order against the original on the same PNGs.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dialogue"))
    from produce import PRESETS, encode

    parallel = root / "parallel"
    parallel.mkdir()
    for name in ("frames", "timing.json", "dialogue.wav"):
        (parallel / name).symlink_to(out / name)
    encode(parallel, PRESETS["preview"], workers=2)
    check(
        movie.read_bytes() == (parallel / "Dialogue.mp4").read_bytes(),
        "Parallell export avviker från referensen",
    )
    check("h264_nvenc" in run("ffmpeg", "-encoders"), "FFmpeg saknar NVENC")
    streams = json.loads(
        run(
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,width,height,avg_frame_rate,nb_frames,duration",
            "-of",
            "json",
            movie,
        )
    )["streams"]
    check([s["codec_name"] for s in streams] == ["h264", "aac"], streams)
    report = dict(
        versions=versions,
        render=info,
        speech_cues=counts,
        streams=streams,
        stages_s=durations,
        total_s=round(sum(durations.values()), 4),
    )
    text = json.dumps(report, indent=2)
    (root / "smoke.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        root = Path(sys.argv[1]).resolve()
        root.mkdir(parents=True)
        main(root)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            main(Path(tmp))
