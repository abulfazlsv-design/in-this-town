"""Single Blender file for the two-minute cut. No rendering."""

from pathlib import Path
import sys, json, bpy
from mathutils import Vector

D = Path(__file__).resolve().parent
ROOT = D.parents[2]
sys.path[:0] = [str(D), str(D.parent), str(ROOT / "dialogue")]
import eli, action, actors, camera, world, overlay, script
from action import key

s = bpy.context.scene
if (
    Path(bpy.data.filepath).resolve() != eli.rig_source()
    or bpy.app.version != (4, 3, 2)
    or bpy.data.actions
):
    raise ValueError("Original V4 rig required")
eli.require_eli(s)
work = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if not work.is_relative_to(ROOT / "local"):
    raise ValueError("Use a private working folder")
opening = "--opening" in sys.argv
plan = json.loads((ROOT / "local/words/master/plan.json").read_text())
plan.update(events={"Crowd": plan["meme"]}, slots=[])
if not opening:
    plan.update(json.loads((work / "audio.json").read_text()))
s["shot"] = "last100-120"
s["rig_sha256"] = eli.RIG_SHA
s.frame_start = 1
s.frame_end = 450 if opening else 3600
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
s.render.dither_intensity = 1.0
s.camera.data.clip_end = 88
world.city()
A = actors.ensemble()
action.MURMUR.clear()
if not opening:
    import performance as perf

    world.interiors()
    perf.props(A)
print("SET", len(s.objects), flush=True)
screen = {}
old = set()
for f in range(1, s.frame_end + 1):
    if f <= 450:
        active = list(action.BLOCKING)
        for name in active:
            action.perform(A[name], name, f, plan)
            # Original opening stores static orientations on the rig. Pin them
            # before the first animated transform in later shots can extrapolate.
            if f == 450 and name != "Crowd":
                root = A[name]["root"]
                key(root, "rotation_euler", f, tuple(root.rotation_euler))
                key(root, "scale", f, tuple(root.scale))
                torso = A[name]["Torso"]
                key(torso, "location", f, tuple(torso.location))
        project = camera.shot(f, plan["impact"], A["Jay"]["root"].location.copy())
    else:
        active, project = perf.direct(A, f, plan)
    for n in (set(A) if f == 1 else old) - set(active):
        key(A[n]["root"], "location", f, (0, 0, -150))
    old = set(active)
    screen[f] = {}
    for n in active:
        a = A[n]
        m = a["root"].matrix_basis @ a["Torso"].matrix_basis @ a["Head"].matrix_basis
        loc = m @ Vector((0, -0.46, 0.63))
        x, y = project(loc)
        top = project(
            m
            @ Vector(
                (
                    0,
                    -0.18,
                    1.93 if n in ["Mother", "Crowd", "Kai", "Jay", "Kit"] else 1.73,
                )
            )
        )[1]
        z = (s.camera.location - loc).length
        if 0.025 < x < 0.975 and 0.076 < y < 0.94 and z > 1.3:
            screen[f][n] = (x, y, top, z)
    # Stable visibility masks for the two reverse angles. The nearer head
    # covers the distant face for the entire shot, including head turns.
    if f < 39:
        screen[f].pop("Eli", None)
    if 78 <= f < 87:
        screen[f].pop("Prince", None)
    if script.frame(62.65) <= f < script.frame(68) or script.frame(
        32.4
    ) <= f < script.frame(35.9):
        # The foreground insert occupies the frame. Do not label hidden faces through it.
        screen[f].clear()
    if f % 450 == 0:
        print("Staged", f, flush=True)
for f, t in script.CUTS:
    if f <= s.frame_end:
        s.timeline_markers.new(t, frame=f)
for row in plan["slots"]:
    s.timeline_markers.new(row["file"], frame=script.frame(row["start"]))
metrics = overlay.track(plan, screen)
print("HUD", metrics, flush=True)
(work / "layout.json").write_text(json.dumps(dict(metrics=metrics, screen=screen)))
# Park unused props and cast below the set right up to each hard cut.
for (ob, attr), samples in list(action.channels.items()):
    if attr != "location" or not (
        ob in [a["root"] for a in A.values()] or (not opening and ob in perf.P.values())
    ):
        continue
    pinned = []
    for f, position in samples:
        if pinned and pinned[-1][1][2] < -89 and pinned[-1][0] < f - 1:
            pinned.append((f - 1, pinned[-1][1]))
        pinned.append((f, position))
    action.channels[ob, attr] = pinned
action.flush()
s.frame_set(1)
s["v4_objects"] = len(s.objects)
s["pending_voices"] = len([r for r in plan["slots"] if not r["recorded"]])
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.region_3d.view_perspective = "CAMERA"
        space.overlay.show_overlays = False
        space.shading.color_type = "MATERIAL"
s.sync_mode = "AUDIO_SYNC"
if bpy.data.sounds or bpy.data.libraries:
    raise ValueError("Private content detected")
bpy.ops.wm.save_as_mainfile(
    filepath=str(work / "Silent.blend"), compress=True, copy=True
)
if not opening:
    ed = s.sequence_editor_create()
    ed.sequences.new_sound(
        "Meme + narration + effects", str(work / "dialogue.wav"), 1, 1
    )
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "Episode.blend"), compress=True)
