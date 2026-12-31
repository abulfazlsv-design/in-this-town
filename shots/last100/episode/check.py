"""Audit both private and public saves in Blender. No image rendering."""

from pathlib import Path
import bpy, sys, json

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D), str(D.parents[2] / "dialogue")]
import eli, script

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
    )
    print(facts)
    (base / "timing.json").write_text(json.dumps(facts, indent=2) + "\n")
