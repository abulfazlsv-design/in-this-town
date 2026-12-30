"""Time static Eli V4 on CPU, then verify every PNG against the approved image."""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess as sp
import sys
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dialogue.eli import IMAGE_SHA, REFERENCE, sha, source
from dialogue.encoding import FILTER


def software_env(folder):
    return dict(
        os.environ,
        LIBGL_ALWAYS_SOFTWARE="1",
        EGL_PLATFORM="surfaceless",
        MESA_SHADER_CACHE_DIR=str(folder),
    )


def measure(mode, folder):
    out = folder / mode
    out.mkdir(parents=True, exist_ok=False)
    copy = out / "input.blend"
    shutil.copyfile(source(), copy)
    env = software_env(out)
    cmd = [
        "blender",
        "-b",
        "--factory-startup",
        "-Y",
        "-t",
        "4",
        "--python-exit-code",
        "1",
        "-P",
        str(ROOT / "tools/eli_probe.py"),
        "--",
    ]
    print(f"Starting {mode}. Log in {out}/blender.log", flush=True)
    with (out / "blender.log").open("w") as log:
        start = time.perf_counter()
        sp.run(
            cmd + [str(start), str(copy), str(out), mode],
            env=env,
            stdout=log,
            stderr=sp.STDOUT,
            check=True,
        )
        end = time.perf_counter()
    data = json.loads((out / "probe.json").read_text())
    data.update(process_s=end - start, source_sha256=sha(copy))
    (out / "render.json").write_text(json.dumps(data, indent=2))
    print(mode, end - start, flush=True)


def seconds(stamp):
    total = 0.0
    for part in stamp.split(":"):
        total = 60 * total + float(part)
    return total


def stages(log, data):
    """Blender's save interval is already included in its total."""
    totals = re.findall(r"^Time: ([\d:.]+) \(Saving: ([\d:.]+)\)", log, re.MULTILINE)
    data["egl_errors"] = [s for s in log.splitlines() if s.startswith("EGL Error")]
    for row, (total, save) in zip(data["frames"], totals, strict=True):
        row.update(blender_s=seconds(total), save_s=seconds(save))
        if data["mode"] == "eevee":
            # Eevee logs sample 1, not sample 0. Keep this separate from Cycles setup.
            first = re.search(
                rf"^Fra:{row['frame']} .*?Time:([\d:.]+).*?Rendering 1 / 16 samples",
                log,
                re.MULTILINE,
            )
            if first:
                row["first_sample_log_s"] = seconds(first[1])
        else:
            samples = {
                int(n): seconds(stamp)
                for stamp, n in re.findall(
                    rf"^Fra:{row['frame']} .*?Time:([\d:.]+).*?\| Sample (\d+)/36$",
                    log,
                    re.MULTILINE,
                )
            }
            row.update(
                setup_s=samples[0], sampling_s=round(samples[36] - samples[0], 2)
            )


def compare(out):
    data = json.loads((out / "render.json").read_text())
    rows = data["frames"]
    if [r["frame"] for r in rows] != list(range(1, 11)) or data["source_sha256"] != sha(
        source()
    ):
        raise ValueError("Missing frames or incorrect source")
    stages((out / "blender.log").read_text(), data)
    times = [r["wall_s"] for r in rows]
    data.update(
        mean_s=statistics.mean(times),
        warm_mean_s=statistics.mean(times[1:]),
        median_s=statistics.median(times),
        mean_save_s=statistics.mean(r["save_s"] for r in rows),
    )
    if data["mode"] == "cycles":
        data.update(
            mean_sampling_s=statistics.mean(r["sampling_s"] for r in rows),
            mean_setup_s=statistics.mean(r["setup_s"] for r in rows),
        )
    dest = out / "filtered"
    dest.mkdir(exist_ok=True)
    t = time.perf_counter()
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-start_number",
            "1",
            "-i",
            str(out / "%02d.png"),
            "-vf",
            FILTER,
            "-frames:v",
            "10",
            "-start_number",
            "1",
            str(dest / "%02d.png"),
        ],
        check=True,
    )
    data["ffmpeg_s"] = time.perf_counter() - t
    reference = Image.open(REFERENCE).convert("RGB")
    for row in rows:
        path = dest / f"{row['frame']:02}.png"
        img = Image.open(path).convert("RGB")
        if img.size != reference.size:
            raise ValueError("Wrong size")
        diff = ImageChops.difference(reference, img)
        red, green, blue = diff.split()
        changed = (
            img.width * img.height
            - ImageChops.lighter(red, ImageChops.lighter(green, blue)).histogram()[0]
        )
        row.update(
            changed_pixels=changed,
            mae_rgb=statistics.mean(ImageStat.Stat(diff).mean),
            filtered_sha256=sha(path),
        )
    data["exact_rgb_frames"] = sum(r["changed_pixels"] == 0 for r in rows)
    data["exact_png_frames"] = sum(r["filtered_sha256"] == IMAGE_SHA for r in rows)
    return data


def summarize(folder):
    if sha(REFERENCE) != IMAGE_SHA:
        raise ValueError("Wrong reference")
    info = json.loads(
        sp.check_output(
            [sys.executable, str(ROOT / "dialogue/cloud_gpu.py")],
            env=software_env(folder),
        )
    )
    info["cpu"] = next(
        line.split(":", 1)[1].strip()
        for line in Path("/proc/cpuinfo").read_text().splitlines()
        if line.startswith("model name")
    )
    quota = Path("/sys/fs/cgroup/cpu.max")
    info["cpu_max"] = quota.read_text().strip() if quota.exists() else None
    info["ffmpeg"] = sp.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]
    info.update(filter=FILTER, reference_sha256=IMAGE_SHA, static_scene=True)
    for mode in ("cycles", "eevee"):
        info[mode] = compare(folder / mode)
    (folder / "performance.json").write_text(json.dumps(info, indent=2) + "\n")
    if info["cycles"]["exact_rgb_frames"] != 10:
        raise ValueError(
            "Cycles did not reproduce every reference pixel. See performance.json"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--analyze-only",
        action="store_true",
        help="Recheck the last run without starting Blender",
    )
    args = parser.parse_args()
    folder = ROOT / "local/eli-perf"
    if not args.analyze_only:
        for mode in ("cycles", "eevee"):
            if (folder / mode).exists():
                parser.error(
                    f"Move {folder} before re-rendering, or use --analyze-only."
                )
        for mode in ("cycles", "eevee"):
            measure(mode, folder)
    summarize(folder)
    print(folder / "performance.json")
