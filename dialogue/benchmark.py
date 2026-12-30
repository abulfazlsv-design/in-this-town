"""Kör i Blender med en förberedd Dialogue.blend. Rendera samma tidpunkt per profil."""

import bpy as b
from pathlib import Path
from time import perf_counter
import sys, json
import struct

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eli import require_eli

require_eli(b.context.scene)
profiles = json.loads(Path(__file__).with_name("presets.json").read_text())
out = Path(sys.argv[-1]).resolve()
out.mkdir(parents=True, exist_ok=False)
sc = b.context.scene
frame = 1 + int(2 * sc.render.fps)
if frame > sc.frame_end:
    frame = (1 + sc.frame_end) // 2
sc.frame_set(frame)
results = {}
vertical = sc.render.resolution_y > sc.render.resolution_x
# Specialprofiler med separat efterbearbetning mäts i compare_render.py.
for name, p in profiles.items():
    if "tuning" in p:
        continue
    if (p["height"] > p["width"]) != vertical:
        continue
    sc.render.resolution_x = p["width"]
    sc.render.resolution_y = p["height"]
    sc.cycles.samples = p["samples"]
    sc.cycles.max_bounces = p["bounces"]
    sc.render.use_persistent_data = False
    sc.render.filepath = str(out / (name + ".png"))
    start = perf_counter()
    b.ops.render.render(write_still=True)
    elapsed = perf_counter() - start
    with open(sc.render.filepath, "rb") as f:
        f.seek(16)
        assert struct.unpack(">II", f.read(8)) == (p["width"], p["height"])
    results[name] = dict(
        **p, frame=frame, device=sc.cycles.device, seconds=round(elapsed, 3)
    )
    (out / "benchmark.json").write_text(json.dumps(results, indent=2))
