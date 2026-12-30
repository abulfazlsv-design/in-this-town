"""Bake the 450-frame V4 episode. Public scene is saved BEFORE adding local sound."""

import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "dialogue")]
import eli
import cast
from action import perform, flush, surface
from camera import shot, layout

s = bpy.context.scene
if (
    Path(bpy.data.filepath).resolve() != eli.rig_source()
    or bpy.app.version != (4, 3, 2)
    or bpy.data.actions
):
    raise ValueError("Start with the unmodified V4 rig")
eli.require_eli(s)
work = Path(sys.argv[-1]).resolve()
if not work.is_relative_to(ROOT / "local") or (work / "Silent.blend").exists():
    raise ValueError("Choose a fresh local take")
plan = json.loads((work / "plan.json").read_text())
if not plan.get("mouth") or plan["draft"]:
    raise ValueError("Missing private performance")
s["shot"] = "last100-v1"
s["rig_sha256"] = eli.RIG_SHA
s.frame_start = 1
s.frame_end = 450
s.render.fps = 30
s.render.fps_base = 1
s.render.resolution_x = 540
s.render.resolution_y = 960
s.render.resolution_percentage = 100
s.render.use_persistent_data = True
s.render.use_sequencer = False
s.render.filepath = "//frames/#####"
s.cycles.device = "GPU"
s.render.image_settings.compression = 8
s.render.image_settings.file_format = "PNG"
for f, name in [
    (1, "NINE"),
    (39, "You disrespect me"),
    (78, "The stare"),
    (87, "One last word"),
    (110, "Out of words"),
    (plan["impact"], "Impact"),
    (151, "Town reveal"),
    (241, "The heir"),
    (266, "Pedestrians"),
    (283, "Millions"),
    (313, "The crossing"),
    (331, "Find Eli"),
    (plan["reveal"], "ONE HUNDRED"),
]:
    s.timeline_markers.new(name, frame=f)
for f, t in zip(plan["meme"] + plan["narration"], plan["words"]):
    s.timeline_markers.new(t, frame=f)
cast.street()
roles = {
    "Kai": ("ffb21f", "482542", "buns"),
    "Prince": ("6c378c", "d49138", "heir"),
    "Bea": ("f45272", "41203b", "buns"),
    "Jay": ("19adba", "47261e", "runner"),
    "Rue": ("ff8135", "301937", "sport"),
    "Crowd": ("da253f", "281d27", "cap"),
    "Eli": ("171926", None, "hoodie"),
}
actors = {name: cast.actor(name, *wardrobe) for name, wardrobe in roles.items()}
actors["Crowd"]["surface"] = surface(actors["Crowd"])
print("Cast ready", len(s.objects), flush=True)
positions = {}
for f in range(1, 451):
    for name, a in actors.items():
        perform(a, name, f, plan)
    projection = shot(f, plan["impact"], actors["Jay"]["root"].location.copy())
    positions[f] = {}
    for name, a in actors.items():
        m = a["root"].matrix_basis @ a["Torso"].matrix_basis @ a["Head"].matrix_basis
        positions[f][name] = projection(m @ Vector((0, -0.7, 0.64)))
    if f % 100 == 0:
        print("Pose", f, flush=True)
layout(plan, positions)
flush()
s.frame_set(1)
s["v4_objects"] = len(s.objects)
# Open directly on the shot, without controls obscuring the performance.
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.region_3d.view_perspective = "CAMERA"
        space.overlay.show_overlays = False
        space.shading.type = "SOLID"
        space.shading.color_type = "MATERIAL"
        space.shading.show_specular_highlight = False
s.sync_mode = "AUDIO_SYNC"

if bpy.data.sounds or bpy.data.libraries:
    raise ValueError("Public copy must have no audio or external libraries")
bpy.ops.wm.save_as_mainfile(
    filepath=str(work / "Silent.blend"), compress=True, copy=True
)
# Never commit this second file. Keep original recordings as individual VSE strips.
editor = s.sequence_editor_create()
for idx, (name, path, start) in enumerate(
    [
        ("Original | Favela", work.parent / "Favela-renare.wav", 1),
        ("Narrator | in this town", work.parent / "narration.mp3", 151),
        ("Ticks and landing", work / "effects.wav", 1),
    ]
):
    snd = editor.sequences.new_sound(name, str(path), idx + 1, start)
    snd.sound.filepath = str(path)
bpy.ops.file.pack_all()
if len(bpy.data.sounds) != 3 or not all(sound.packed_file for sound in bpy.data.sounds):
    raise ValueError("Missing audio")
bpy.ops.wm.save_as_mainfile(filepath=str(work / "Episode.blend"), compress=True)
print("Saved both copies", flush=True)
