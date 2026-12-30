"""Measure ten independent PNG renders in one Blender process. No scene writes."""

import json
import sys
import time
from pathlib import Path

import bpy

ready = time.perf_counter()
start, src, dest, mode = sys.argv[sys.argv.index("--") + 1 :]
out = Path(dest)
before = time.perf_counter()
bpy.ops.wm.open_mainfile(filepath=src, load_ui=False, use_scripts=False)
loaded = time.perf_counter()
scene = bpy.context.scene
r = scene.render
c = scene.cycles
if bpy.app.version != (4, 3, 2) or bpy.data.actions or bpy.data.libraries:
    raise RuntimeError("Expected static, self-contained Eli V4 in Blender 4.3.2")
if mode == "eevee":
    r.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
elif mode == "cycles":
    c.device = "CPU"
    r.use_persistent_data = True
else:
    raise ValueError(mode)
r.image_settings.compression = 8
report = {
    "mode": mode,
    "blender": bpy.app.version_string,
    "startup_s": ready - float(start),
    "load_s": loaded - before,
    "engine": r.engine,
    "camera": scene.camera.name,
    "objects": len(scene.objects),
    "width": r.resolution_x,
    "height": r.resolution_y,
    "percent": r.resolution_percentage,
    "view": scene.view_settings.view_transform,
    "png_compression": r.image_settings.compression,
    "threads": r.threads,
    "persistent": r.use_persistent_data,
    "frames": [],
}
if mode == "cycles":
    report.update(
        device=c.device,
        samples=c.samples,
        bounces=c.max_bounces,
        adaptive=c.use_adaptive_sampling,
        threshold=c.adaptive_threshold,
        denoise=c.use_denoising,
        animated_seed=c.use_animated_seed,
    )
else:
    report.update(
        samples=scene.eevee.taa_render_samples,
        shadows=scene.eevee.use_shadows,
        raytracing=scene.eevee.use_raytracing,
    )
print(json.dumps(report), flush=True)
seq = time.perf_counter()
for i in range(1, 11):
    t = time.perf_counter()
    scene.frame_set(i)
    r.filepath = str(out / f"{i:02}.png")
    bpy.ops.render.render(write_still=True)
    stop = time.perf_counter()
    report["frames"].append({"frame": i, "wall_s": stop - t})
    report["sequence_s"] = stop - seq
    (out / "probe.json").write_text(json.dumps(report, indent=2))
