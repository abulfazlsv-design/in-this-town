"""Attach local speech timing to the checked Eli working copy on future dialogue jobs."""

import json
from math import ceil
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eli
from eli_mouth import mouth_scale

out = Path(sys.argv[-2]).resolve()
preset = json.loads(Path(__file__).with_name("presets.json").read_text())[sys.argv[-1]]
data = json.loads((out / "timing.json").read_text())
sc = bpy.context.scene
if (
    Path(bpy.data.filepath).resolve() != eli.rig_source()
    or data.get("visual_standard") != eli.STYLE
):
    raise ValueError("Fel Eli-arbetskopia")
eli.require_eli(sc)
sc.frame_start = 1
sc.frame_end = ceil(data["duration"] * preset["fps"] - 1e-9)
sc.render.fps = preset["fps"]
sc.render.resolution_x = preset["width"]
sc.render.resolution_y = preset["height"]
sc.render.use_persistent_data = True
sc.render.use_sequencer = False
sc.render.filepath = "//frames/"
for actor in eli.CAST:
    ctrl = sc.objects[actor + ".Mouth"]
    for f in range(1, sc.frame_end + 1):
        ctrl.scale = mouth_scale(data["lines"], actor, (f - 0.5) / sc.render.fps)
        ctrl.keyframe_insert("scale", frame=f)
sc.frame_set(1)
sc.sequence_editor_create().sequences.new_sound(
    "Dialogue", str(out / "dialogue.wav"), 1, 1
)
(out / "cuts.json").write_text(json.dumps({"planned": []}))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Dialogue.blend"), compress=True)
