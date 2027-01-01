"""Audit the saved take with Blender, without rendering a frame."""

from pathlib import Path
import bpy, json, sys, wave

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "dialogue"))
import eli
from eli_mouth import mouth_scale

s = bpy.context.scene
path = Path(bpy.data.filepath)
meta = json.loads(path.with_name("timing.json").read_text())
eli.require_eli(s)
assert (
    s.render.engine,
    s.cycles.device,
    s.cycles.samples,
    s.cycles.max_bounces,
    s.render.resolution_percentage,
    s.view_settings.view_transform,
) == ("CYCLES", "GPU", 36, 3, 100, "Standard")
assert (s.frame_end, s.render.fps, s.render.fps_base) == (1500, 30, 1)
assert (
    len(bpy.data.hair_curves) > 0
    and sum(len(g.curves) for g in bpy.data.hair_curves) == 37760
)
external = bpy.utils.blend_paths(packed=False, absolute=True)
assert not bpy.data.libraries
assert (
    s["pending_voices"] == meta["pending_voices"]
    and len(s.timeline_markers) == meta["cuts"] + 12
)
if path.name == "Episode.blend":
    assert len(bpy.data.sounds) == 1 and bpy.data.sounds[0].packed_file
    import hashlib

    assert all(Path(p).name == "dialogue.wav" for p in external)
    assert (
        hashlib.sha256(bpy.data.sounds[0].packed_file.data).hexdigest()
        == meta["mix_sha256"]
    )
    strip = s.sequence_editor.sequences_all["Fluffy"]
    assert strip.frame_start == 1 and strip.frame_final_duration == 1500
else:
    eli.check_scene_file(path)
    assert (
        not external
        and not bpy.data.sounds
        and (s.sequence_editor is None or len(s.sequence_editor.sequences_all) == 0)
    )
if (path.parent / "audio.json").is_file():
    plan = json.loads(path.with_name("audio.json").read_text())
    rows = plan["slots"]
    wav = path.with_name("dialogue.wav")
    assert eli.sha(wav) == meta["mix_sha256"]
    with wave.open(str(wav)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getnframes()) == (
            48000,
            2,
            2400000,
        )
else:
    assert meta["pending_voices"] == 12
    rows = []


def values(o, prop):
    channels = [fc for fc in o.animation_data.action.fcurves if fc.data_path == prop]
    assert channels, (o.name, prop)
    return lambda f: tuple(fc.evaluate(f) for fc in channels)


tests = opened = 0
for name in ["Eli", "Mother", "Bea", "Finn", "Rue", "Kai", "Jay", "Crowd"]:
    m = s.objects[name + ".Mouth"]
    scale = values(m, "scale")
    hide = [values(c, "hide_render") for c in m.children if c.type == "MESH"]
    assert len(hide) == 3
    spoken = [r for r in rows if r["role"] == name and r.get("mouth")]
    for f in range(1, 1501):
        want = mouth_scale(spoken, name, (f - 1) / 30)
        assert max(abs(a - b) for a, b in zip(want, scale(f))) < 0.00001, (name, f)
        closed = want == (1.0, 1.0, 1.0) or want[2] <= 0.265
        assert all(vis(f) == (float(closed),) for vis in hide), (name, f)
        opened += not closed
        tests += 1
assert bool(opened) == (meta["pending_voices"] == 0)
for o, prop in [
    (s.camera, "location"),
    (s.camera, "rotation_euler"),
    (s.objects["Hamster.Head"], "rotation_euler"),
    (s.objects["Hamster"], "location"),
]:
    v = values(o, prop)
    assert v(1) == v(1500) and any(v(1) != v(f) for f in (68, 112, 161, 1200)), (
        o.name,
        prop,
        v(1),
        v(1500),
        v(1200),
    )
pie = values(s.objects["Beef patty"], "hide_render")
assert sum(pie(f) == (0.0,) for f in range(1, 1501)) == 55
for text in ("FAKE IT LIKE ELI,", "OR DANCE LIKE YOURSELF?"):
    title = values(s.objects["Title " + text], "location")
    assert title(1320)[2] > 0 and all(title(f)[2] < 0 for f in range(1321, 1501))
print(
    "Verified",
    path.name,
    tests,
    "mouth samples,",
    opened,
    "open,",
    meta["pending_voices"],
    "pending voices",
    meta["cuts"],
    "camera setups, loop and end card",
)
