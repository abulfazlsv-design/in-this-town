"""Audit both private and public saves in Blender. No image rendering."""

from pathlib import Path
import bpy, sys, json

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2] / "dialogue")]
import eli, script


def audit_motion(scene, folder):
    from mathutils import Matrix, Vector, Euler
    from timeline import mouth_at
    from eli_mouth import mouth_scale
    from functools import lru_cache

    @lru_cache(None)
    def channels(obj, attr):
        anim = obj.animation_data
        return [
            anim.action.fcurves.find(attr, index=i) if anim and anim.action else None
            for i in range(3 if attr != "hide_render" else 1)
        ]

    def sample(obj, attr, f):
        value = getattr(obj, attr)
        if attr == "hide_render":
            value = (value,)
        return tuple(
            fc.evaluate(f) if fc else value[i]
            for i, fc in enumerate(channels(obj, attr))
        )

    audio = json.loads((folder / "audio.json").read_text())
    assert len(audio["slots"]) == len(script.LINES)
    assert sum(not row["recorded"] for row in audio["slots"]) == scene["pending_voices"]
    opening = json.loads((D.parents[2] / "local/words/master/plan.json").read_text())
    lines = [dict(speaker="Crowd", start=0, end=3.96, mouth=opening["mouth"])] + [
        row for row in audio["slots"] if row.get("mouth")
    ]
    for name in script.BASE:
        obj = scene.objects[name + ".Mouth"]
        inside = [part for part in obj.children if part.type == "MESH"]
        assert inside
        for f in range(1, 3601):
            t = (f - 0.5 if f <= 450 else f - 1) / 30
            line = next(
                (k for k in lines if k["speaker"] == name and mouth_at(k, t)), None
            )
            expected = mouth_scale([line], name, t) if line else (1, 1, 1)
            assert (
                max(abs(x - y) for x, y in zip(sample(obj, "scale", f), expected))
                < 1e-5
            ), (name, f)
            closed = not line or expected[2] <= 0.265
            assert all(
                bool(sample(part, "hide_render", f)[0]) == closed for part in inside
            ), (name, f, "lips")

    # Evaluate baked root, hip and ankle transforms without drawing any images.
    def local(obj, f):
        return Matrix.LocRotScale(
            Vector(sample(obj, "location", f)),
            Euler(sample(obj, "rotation_euler", f)),
            Vector(sample(obj, "scale", f)),
        )

    drift = []
    for name, lo, hi in [
        ("Eli", 35.9, 41.53),
        ("Eli", 41.57, 43.95),
        ("Eli", 81.27, 82.5),
        ("Mother", 81.27, 82.5),
        ("Eli", 84.2, 87),
        ("Eli", 91.4, 92.9),
        ("Mother", 96.57, 100.63),
        ("Eli", 95.6, 97),
    ]:
        obj = scene.objects[name]
        last = {}
        for f in range(script.frame(lo), script.frame(hi)):
            root = local(obj, f)
            for side in ("R", "L"):
                hip = scene.objects[name + ".Hip." + side]
                ankle = scene.objects[name + ".Foot." + side]
                loc = (root @ local(hip, f) @ local(ankle, f)).translation
                if abs(sample(hip, "location", f)[2] - 1.98) < 1e-6:
                    if side in last:
                        drift.append((loc - last[side]).length)
                    last[side] = loc
                else:
                    last.pop(side, None)
    assert drift and max(drift) < 0.00015, max(drift)
    return dict(
        checked_mouth_frames=len(script.BASE) * 3600,
        planted_pairs=len(drift),
        max_ankle_drift=max(drift),
        facade_gap=scene["facade_gap"],
    )


scene = bpy.context.scene
path = Path(bpy.data.filepath)
base = path.parent
eli.require_eli(scene)
assert bpy.app.version == (4, 3, 2) and scene["shot"] == "last100-120"
assert (
    scene.frame_start,
    scene.frame_end,
    scene.render.fps,
    scene.render.fps_base,
) == (1, 3600, 30, 1)
assert (
    scene.render.engine,
    scene.cycles.samples,
    scene.cycles.max_bounces,
    scene.cycles.device,
) == ("CYCLES", 36, 3, "GPU")
assert (
    scene.render.resolution_percentage == 100
    and scene.view_settings.view_transform == "Standard"
)
assert bpy.data.fonts["Poppins Bold"].packed_file
if path.name == "Episode.blend":
    assert (
        len(bpy.data.sounds) == 1
        and bytes(bpy.data.sounds[0].packed_file.data)
        == (base / "dialogue.wav").read_bytes()
    )
    print("Packed private soundtrack OK")
else:
    assert (
        path.name == "Silent.blend"
        and not bpy.data.sounds
        and not (scene.sequence_editor and len(scene.sequence_editor.sequences_all))
    )
    assert not [a for a in bpy.data.images if a.source == "FILE" and a.filepath]
    layout = json.loads((base / "layout.json").read_text())
    assert len(layout["screen"]) == script.END and layout["metrics"]["omitted"] == 0
    shots = dict(script.CUTS)
    assert all(scene.timeline_markers[k].frame == f for f, k in shots.items())
    points = sorted(
        set(
            [1, 3600]
            + [k + j for k in shots for j in (-1, 0, 1) if k + j > 0]
            + [f for f, *_ in script.TRANSFERS]
        )
    )
    for f in points:
        scene.frame_set(f)
        assert scene.camera.matrix_world.determinant() > 0.99
        if f <= 450:
            assert abs(scene.objects["Eli"].rotation_euler.z + 0.06) < 0.00001
            assert abs(scene.objects["Jay"].rotation_euler.z - 1.57079633) < 0.00001
        if f > 450 and scene["pending_voices"] == len(script.LINES):
            assert all(
                tuple(scene.objects[n + ".Mouth"].scale) == (1, 1, 1)
                for n in ("Eli", "Mother", "Jay", "Doctor")
            )
    facts = dict(
        visual_standard=eli.STYLE,
        rig_sha256=eli.RIG_SHA,
        scene_sha256=eli.sha(path),
        mix_sha256=eli.sha(base / "dialogue.wav"),
        packed_audio_public=0,
        frames=3600,
        fps=30,
        size=[540, 960],
        shots=len(shots),
        samples=36,
        bounces=3,
        pending_voices=scene["pending_voices"],
        sampled_frames=len(points),
        **layout["metrics"],
        **audit_motion(scene, base),
    )
    print(facts)
    (base / "timing.json").write_text(json.dumps(facts, indent=2) + "\n")
