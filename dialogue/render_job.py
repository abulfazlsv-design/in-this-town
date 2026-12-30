"""One render path for the Eli V4 benchmark and new productions."""

import json
import os
import re
from pathlib import Path
import subprocess as sp
from time import perf_counter

if __package__:
    from . import eli
else:
    import eli

HERE = Path(__file__).resolve().parent
RENDERERS = ("cpu", "optix", "cuda", "eevee")
GPU = RENDERERS[1:]


def from_benchmark(path):
    report = json.loads(path.read_text())
    if not (
        report.get("renderer") in GPU
        and report.get("device")
        and report.get("frames") == 150
        and report.get("size") == [512, 910]
        and report.get("fps") == 30
        and report.get("pipeline") == eli.STYLE
        and report.get("encoder", "x264") in ("x264", "veryfast", "nvenc")
        and report.get("filter_workers", 0) in range(9)
        and 0 < report.get("total_s", 0) < 22.5
    ):
        raise ValueError("Kräver ett godkänt GPU-tidsprov under 22,5 s för 150 rutor.")
    return report["renderer"]


def select_renderer(saved, requested):
    choice = requested or saved.get("renderer", "cpu")
    if choice not in RENDERERS or choice != saved.get("renderer", choice):
        raise ValueError("Använd samma renderare som vid prepare.")
    return choice


def environment(renderer):
    env = os.environ.copy()
    if renderer == "eevee":
        # Force GLVND to load only NVIDIA, even if Mesa is installed for CPU tests.
        vendor = Path("/usr/share/glvnd/egl_vendor.d/10_nvidia.json")
        if not vendor.is_file():
            raise RuntimeError(
                "NVIDIA EGL saknas. Kräver NVIDIA Container Toolkit med graphics."
            )
        env.pop("DISPLAY", None)
        env.pop("WAYLAND_DISPLAY", None)
        env["__EGL_VENDOR_LIBRARY_FILENAMES"] = str(vendor)
        env["__GLX_VENDOR_LIBRARY_NAME"] = "nvidia"
    return env


def frame_times(log, count):
    """Blender's per-frame totals include image writes, but exclude startup."""

    def seconds(stamp):
        value = 0.0
        for part in stamp.split(":"):
            value = value * 60 + float(part)
        return value

    stamps = re.findall(r"^Time: ([\d:.]+) \(Saving: ([\d:.]+)\)", log, re.MULTILINE)
    if len(stamps) != count:
        return {"frame_times_available": False}
    frames = [seconds(total) for total, _ in stamps]
    return {
        "frame_times_available": True,
        "frame_s": frames,
        "png_save_s": sum(seconds(save) for _, save in stamps),
        "warm_mean_s": sum(frames[1:]) / (count - 1) if count > 1 else None,
    }


def render(scene, out, renderer, count, cancel=None):
    if renderer not in RENDERERS or count < 1:
        raise ValueError((renderer, count))
    eli.check_scene_file(scene)
    raw = out / "frames"
    raw.mkdir(exist_ok=True)
    if any(raw.glob("*.png")):
        raise FileExistsError("Använd en ny mapp för att undvika blandade bildrutor.")
    cmd = [
        "blender",
        "-b",
        "-Y",
        "--python-exit-code",
        "1",
        "--python-expr",
        'import time; print("TOWN_READY", time.perf_counter(), flush=True)',
        str(scene),
        "--python-expr",
        'import time; print("TOWN_LOADED", time.perf_counter(), flush=True)',
        "-P",
        str(HERE / "render_tuning.py"),
        "-o",
        str(raw / "#####"),
        "-s",
        "1",
        "-e",
        str(count),
        "-a",
        "--",
        renderer,
    ]
    log = out / "render.log"
    start = perf_counter()
    with log.open("w") as stream:
        with sp.Popen(
            cmd, env=environment(renderer), stdout=stream, stderr=sp.STDOUT
        ) as result:
            while result.poll() is None:
                if cancel is None:
                    result.wait()
                elif cancel.wait(0.025):
                    result.kill()
                    raise RuntimeError("Avbröt Blender efter kodningsfel")
    seconds = perf_counter() - start
    text = log.read_text(errors="replace")
    if result.returncode:
        raise RuntimeError(f"Blender ({result.returncode}): {text[-1600:]}")
    info = next(
        (json.loads(s[12:]) for s in text.splitlines() if s.startswith("TOWN_RENDER ")),
        {},
    )
    if info.get("renderer") != renderer or not info.get("device"):
        raise RuntimeError("Blender bekräftade inte renderaren.")
    if len(list(raw.glob("*.png"))) != count:
        raise RuntimeError("Fel antal PNG-filer.")
    info.update(blender_s=seconds, frames=count, **frame_times(text, count))
    points = dict(re.findall(r"^TOWN_(READY|LOADED) ([\d.]+)$", text, re.MULTILINE))
    if "READY" in points and "LOADED" in points:
        ready = float(points["READY"])
        info.update(startup_s=ready - start, load_s=float(points["LOADED"]) - ready)
    (out / "render.json").write_text(json.dumps(info, indent=2) + "\n")
    return info
