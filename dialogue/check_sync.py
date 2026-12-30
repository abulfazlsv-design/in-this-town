"""Check packed speech and both original face controls, including rests."""

import json
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eli
from eli_mouth import mouth_scale

sc = bpy.context.scene
eli.require_eli(sc)
lines = json.loads(Path(bpy.data.filepath).with_name("timing.json").read_text())[
    "lines"
]
assert len(bpy.data.sounds) == 1 and bpy.data.sounds[0].packed_file
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f)
    active = 0
    for actor in eli.CAST:
        expected = mouth_scale(lines, actor, (f - 0.5) / sc.render.fps)
        active += expected != (1.0, 1.0, 1.0)
        assert (
            max(
                abs(x - y) for x, y in zip(sc.objects[actor + ".Mouth"].scale, expected)
            )
            < 1e-5
        )
    assert active <= 1
print(sc.frame_end, "frames checked")
