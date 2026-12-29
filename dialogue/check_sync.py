"""Kontrollera nycklar mot varje spelares Rhubarb-data i sparad Blender-fil."""

from pathlib import Path
import json, sys
import bpy as b

sys.path.insert(0, str(Path(__file__).parent))
from timeline import mouth_at

sc = b.context.scene
lines = json.loads(Path(b.data.filepath).with_name("timing.json").read_text())["lines"]
assert len(b.data.sounds) == 1 and b.data.sounds[0].packed_file
used = set()
silence = 0
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f)
    t = (f - 0.5) / sc.render.fps
    active = []
    for name in ("Kim", "Rio"):
        line = next(
            (x for x in lines if x["speaker"] == name and x["start"] <= t < x["end"]),
            None,
        )
        expected = mouth_at(line, t) if line else {}
        for j in range(3):
            obj = b.data.objects[f"{name}.mouth.{j}"]
            for k in obj.data.shape_keys.key_blocks[1:]:
                assert abs(k.value - expected.get(k.name, 0)) < 1e-4, (
                    name,
                    f,
                    k.name,
                    k.value,
                    expected,
                )
            if not expected:
                assert abs(obj.scale.z - 1) < 1e-5
        used.update(expected)
        if expected:
            active.append(name)
    assert len(active) <= 1, f
    if not active:
        silence += 1
print(
    sc.frame_end,
    "frames checked;",
    silence,
    "rest frames; active shapes:",
    sorted(used),
)
