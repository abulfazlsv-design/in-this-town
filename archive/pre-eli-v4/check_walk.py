"""Kör i Blender med en redan förberedd walktest/job.json."""

from pathlib import Path
import runpy
import sys
import bpy
from mathutils import Vector

job = Path(sys.argv[-1])
sys.argv = ["check_walk", str(job), "0"]
scene = runpy.run_path(str(Path(__file__).with_name("scene.py")))
assert scene["p"]["frames"] == 90
contacts = {}
count = 0
for frame in range(90):
    t = frame / 30
    scene["pose"](t)
    bpy.context.view_layer.update()
    assert abs(scene["mouth"].scale.z - 0.14) < 1e-5
    for side, *_, shoe in scene["limbs"]:
        phase = t + (side == 1) * 0.5
        for edge in (-0.525, 0.335):
            bottom = shoe.matrix_world @ Vector((0, edge, -0.23))
            assert bottom.z > -1e-5, (frame, side, bottom)
        if phase % 1 <= 0.56:
            anchor = contacts.setdefault((side, int(phase)), bottom.copy())
            assert abs(bottom.z) < 1e-5 and (bottom - anchor).length < 1e-5
            count += 1
print("Verifierade markkontakter:", count)
