"""Jämför samma rutor i en sparad 1080 × 1920-scen, utan att ändra filen."""

from pathlib import Path
import argparse
import json
import os
import re
import subprocess as sp
from time import perf_counter

from denoise import filter_image, require_oidn

HERE = Path(__file__).parent.resolve()
FRAMES = (36, 121, 170)
MODES = (
    "reference",
    "eevee4",
    "eevee2",
    "cycles1",
    "cycles2",
    "cycles3",
    "cull",
    "fast60",
)


def render(scene, out, mode, frames):
    from eli import check_scene_file

    check_scene_file(scene)
    log = out / (mode + ".log")
    seq = ",".join(map(str, frames))
    start = perf_counter()
    with log.open("w") as stream:
        sp.run(
            [
                "blender",
                "-b",
                "-Y",
                str(scene),
                "--python-exit-code",
                "1",
                "-P",
                str(HERE / "render_tuning.py"),
                "-o",
                str(out / (mode + "-####")),
                "-f",
                seq,
                "--",
                mode,
            ],
            env=dict(os.environ, MESA_SHADER_CACHE_DIR=str(out / "mesa")),
            stdout=stream,
            stderr=sp.STDOUT,
            check=True,
        )
    wall = perf_counter() - start
    return {"seconds": read_times(log, frames), "process_seconds": round(wall, 3)}


def read_times(log, frames):
    times = [
        round(int(m) * 60 + float(s), 3)
        for m, s in re.findall(r"Time: (\d+):([\d.]+) \(Saving", log.read_text())
    ]
    if len(times) != len(frames):
        raise RuntimeError(f"Kontrollera {log}")
    return times


def finish(src, dest, mode):
    if mode == "reference":
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-n",
                "-i",
                str(src),
                "-vf",
                "nlmeans=s=6:p=5:r=11",
                "-frames:v",
                "1",
                str(dest),
            ],
            check=True,
        )
    elif mode.startswith("eevee"):
        return src
    else:
        filter_image(src, dest)
    return dest


def ssim(ref, test):
    # Samma Y-kanal och samma skalning, före den gemensamma färgjusteringen.
    result = sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(ref),
            "-i",
            str(test),
            "-filter_complex",
            "[0:v]format=gray[a];[1:v]format=gray[b];[a][b]ssim",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
        text=True,
    )
    return float(re.search(r"All:([0-9.]+)", result.stderr).group(1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--frames", type=int, nargs="+", default=FRAMES)
    parser.add_argument(
        "--methods",
        choices=MODES[1:],
        nargs="+",
        default=["eevee4", "eevee2", "fast60"],
    )
    args = parser.parse_args()
    require_oidn()
    out = args.out.resolve()
    out.mkdir(parents=True)
    (out / "mesa").mkdir()
    frames = args.frames
    results = {"frames": frames}
    refs = {}
    for mode in ["reference", *dict.fromkeys(args.methods)]:
        row = render(args.scene.resolve(), out, mode, frames)
        row.update(filter_seconds=[], ssim=[])
        for f in frames:
            src = out / f"{mode}-{f:04d}.png"
            start = perf_counter()
            image = finish(src, out / ("out-" + src.name), mode)
            row["filter_seconds"].append(round(perf_counter() - start, 3))
            if mode == "reference":
                refs[f] = image
            row["ssim"].append(ssim(refs[f], image))
        results[mode] = row
        print(mode, row, flush=True)
        (out / "results.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
