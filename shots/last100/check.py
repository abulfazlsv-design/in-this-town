"""Read back both saved scenes without rendering. Run on local/.../Silent.blend."""

import sys, json, hashlib
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "dialogue")]
import eli, story


def audit():
    path = Path(bpy.data.filepath)
    s = bpy.context.scene
    eli.require_eli(s)
    assert (
        not bpy.data.sounds
        and (not s.sequence_editor or not s.sequence_editor.sequences)
        and not bpy.data.libraries
    )
    assert bpy.data.fonts["Poppins Bold"].packed_file
    assert (
        s.render.engine,
        s.cycles.device,
        s.cycles.samples,
        s.cycles.max_bounces,
    ) == ("CYCLES", "GPU", 36, 3)
    assert (
        not s.render.use_sequencer
        and s.render.resolution_percentage == 100
        and s.render.fps_base == 1
    )
    o = s.objects
    plan = json.loads((path.parent / "plan.json").read_text())
    assert all(plan[k] == v for k, v in story.schedule().items())
    labels = [(x, x.parent) for x in o if x.name.startswith("Letters")]

    def project(p):
        return world_to_camera_view(s, s.camera, p)

    caps = {
        f: (" ".join(t).upper(), w)
        for f, g, t, w in story.captions(plan)
        for f in range(f, g)
    }
    actions = len(bpy.data.actions)
    crowd = 0
    min_margin = 1
    blinks = 0
    open_frames = 0
    contacts = {}
    worst = 0
    walkers = ["Jay", "Eli", "Rue"]
    soles = {
        (actor, side): min(
            o[actor + ".Foot." + side].children, key=lambda x: x.location.z
        )
        for actor in walkers
        for side in ["R", "L"]
    }
    low = 1
    for f in range(1, 451):
        s.frame_set(f)
        visible = {x.data.body: x for x, a in labels if a.location.z < 0}
        for title in visible.values():
            for pt in title.bound_box:
                x, y, z = project(title.matrix_world @ Vector(pt))
                assert z > 0 and 0 < x < 1 and 0 < y < 1, (f, title.data.body, x, y)
                min_margin = min(min_margin, x, y, 1 - x, 1 - y)
        if f in caps:
            t, w = caps[f]
            fmt = visible[t].data.body_format
            assert (
                "".join(c for c, b in zip(t, fmt) if b.material_index == 1)
                == t.split()[w]
            ), (f, t)
        if f <= 150 and not 78 <= f < 87:
            n, _ = story.counter(f, 9, plan["meme"])
            assert f"{n} WORD{'S' if n != 1 else ''} LEFT" in visible, (f, visible)
        if 151 <= f <= 240:
            crowd = max(crowd, sum(t[0].isdigit() for t in visible))
        if f == 300:
            assert "8,472,193 WORDS LEFT" in visible
        assert ("100 WORDS LEFT" in visible) == (f >= plan["reveal"])
        role = (
            "Crowd"
            if f < 78 or 87 <= f < 171
            else "Kai"
            if f < 87
            else "Bea"
            if f < 241 or 266 <= f < 283
            else "Prince"
            if f < 313
            else "Jay"
            if f < 331
            else "Eli"
        )
        u, v, d = project(o[role + ".Head"].matrix_world @ Vector((0, -0.7, 0.64)))
        assert d > 0 and 0.06 < u < 0.94 and 0.25 < v < 0.81, (role, f, u, v)
        for name in ["Eli", "Kai", "Crowd"]:
            mouth = o[name + ".Mouth"]
            inside = [x for x in mouth.children if x.type == "MESH"]
            assert inside
            if name != "Crowd" or f >= 120:
                assert all(x.hide_render for x in inside), (f, name)
            else:
                open_frames += int(any(not x.hide_render for x in inside))
        for name in walkers:
            grounded = False
            for side in ["R", "L"]:
                index = (name, side)
                foot = o[name + ".Foot." + side]
                pos = foot.matrix_world.translation.copy()
                sole = soles[index]
                bottom = min(
                    sole.matrix_world[2].dot(v.co.to_4d()) for v in sole.data.vertices
                )
                low = min(low, bottom)
                assert bottom >= 0, (f, name, side, bottom)
                if abs(pos.z - 0.006 - 0.372 * o[name].scale.x) < 0.00001:
                    grounded = True
                    if index in contacts:
                        worst = max(worst, (pos - contacts[index]).length)
                    else:
                        contacts[index] = pos
                else:
                    contacts.pop(index, None)
            assert grounded, (f, name, pos)
        blinks += int(o["Eli.Pupil.R"].scale.z < 0.1)
        if f % 75 == 0:
            print("Checked", f, flush=True)
    assert worst < 0.0001, worst
    assert crowd >= 3 and blinks and open_frames
    report = dict(
        visual_standard=eli.STYLE,
        rig_sha256=eli.RIG_SHA,
        scene_sha256=eli.sha(path),
        duration=15,
        frames=450,
        fps=30,
        renderer="optix",
        resolution=[540, 960],
        samples=36,
        bounces=3,
        checked_frames=450,
        max_planted_drift=worst,
        min_walking_sole_z=low,
        actions=actions,
        packed_audio_public=0,
        highlighted_words=len(plan["words"]),
        max_town_counters=crowd,
        margin=round(min_margin, 4),
        speaker_open_frames=open_frames,
        eli_blink_frames=blinks,
        impact=plan["impact"],
        reveal=plan["reveal"],
        rendered=False,
        mix_sha256=eli.sha(path.parent / "dialogue.wav"),
    )
    bpy.ops.wm.open_mainfile(
        filepath=str(path.parent / "Episode.blend"), use_scripts=False
    )
    s = bpy.context.scene
    eli.require_eli(s)
    assert len(bpy.data.actions) == actions and len(bpy.data.sounds) == 3
    for strip in s.sequence_editor.sequences:
        source = (
            path.parent / strip.sound.name
            if strip.channel == 3
            else path.parent.parent / strip.sound.name
        )
        assert strip.frame_start == (151 if strip.channel == 2 else 1)
        assert (
            eli.sha(source) == hashlib.sha256(strip.sound.packed_file.data).hexdigest()
        )
    (path.parent / "timing.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


audit()
