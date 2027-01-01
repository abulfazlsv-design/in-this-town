"""Blender audit of all face channels in the saved take, without rendering."""

import sys, json, bpy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storyboard import END
from eli_mouth import mouth_scale
import eli

s = bpy.context.scene
path = Path(bpy.data.filepath)
eli.check_scene_file(path)
eli.require_eli(s)
plan = json.loads(path.with_name("audio.json").read_text())
assert not bpy.data.sounds and not bpy.data.libraries
assert (s.cycles.samples, s.cycles.max_bounces, s.render.engine, s.cycles.device) == (
    36,
    3,
    "CYCLES",
    "GPU",
)


def value(obj, k, f):
    return [
        fc.evaluate(f) for fc in obj.animation_data.action.fcurves if fc.data_path == k
    ]


checks = spoken = 0
for n in ("Eli", "Boss", "Kai", "Rue", "Crowd", "New"):
    mouth = s.objects[n + ".Mouth"]
    inside = [o for o in mouth.children if o.type == "MESH"]
    assert len(inside) == 3
    for f in range(1, END + 1):
        t = (f - 1) / 30
        rows = [r for r in plan["slots"] if r["role"] == n and r.get("mouth")]
        scale = mouth_scale(rows, n, t)
        actual = value(mouth, "scale", f)
        assert (
            len(actual) == 3 and max(abs(a - b) for a, b in zip(actual, scale)) < 1e-5
        ), (n, f)
        closed = scale == (1, 1, 1) or scale[2] <= 0.265
        assert all(value(o, "hide_render", f) == [float(closed)] for o in inside), (
            n,
            f,
        )
        checks += 1
        spoken += int(not closed)
assert bool(spoken) == bool(any(r.get("mouth") for r in plan["slots"]))
assert s["pending_voices"] == sum(not r["recorded"] for r in plan["slots"])
assert len(value(s.camera, "location", 1)) == 3
print(
    "VERIFIED",
    checks,
    "mouth checks",
    spoken,
    "open",
    s["pending_voices"],
    "missing recordings",
    s["facade_gap"],
    "facade gap",
)
