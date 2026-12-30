"""Reopen the saved shot and audit all 150 frames in Blender. No render calls."""

import json
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "dialogue"))
import itertools

import eli
from rigs import snapshot


def tree(part):
    return BVHTree.FromPolygons(
        [part.matrix_world @ v.co for v in part.data.vertices],
        [p.vertices[:] for p in part.data.polygons],
    )


def check(condition, label):
    if not condition:
        raise ValueError(label)


def audit(path):
    check(Path(bpy.data.filepath).resolve() == eli.rig_source(), "rig")
    base = snapshot(bpy.context.scene)
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    o = sc.objects
    eli.require_eli(sc)
    actors = (*eli.CAST, "Passer")
    check(sc.get("shot") == "hello-v1" and sc.cycles.device == "GPU", "scene")
    check(
        (sc.frame_start, sc.frame_end, sc.render.fps, sc.render.fps_base)
        == (1, 150, 30, 1),
        "time",
    )
    check(
        not bpy.data.sounds
        and (not sc.sequence_editor or not sc.sequence_editor.sequences_all)
        and not bpy.data.libraries,
        "silent packed scene",
    )
    after = snapshot(sc)
    check(base[2:] == after[2:], "materials, world, settings")
    moving = {sc.camera.name}
    for name in actors:
        moving.add(name)
        moving.update(x.name for x in o[name].children_recursive)
        mouth = o[name + ".Mouth"]
        check(not mouth.animation_data and len(mouth.children) == 4, "mouth keys")
        check(
            [p.type for p in mouth.children if not p.hide_render] == ["CURVE"],
            "closed mouth",
        )
    for name, entry in base[0].items():
        new = after[0][name]
        check(entry[:2] == new[:2] and entry[3:] == new[3:], name)
        if entry[2] != new[2]:
            check(o[name].parent.name.endswith(".Mouth") and new[2], "visibility")
        if name not in moving:
            check(not o[name].animation_data and base[1][name] == after[1][name], name)
    poles = [tree(o[n]) for n in ("Block.022", "Block.023")]
    contacts = {}
    worst = 0
    low = 1.0
    blinks = {actor: 0 for actor in actors}
    visible = {actor: 0 for actor in actors}
    planted = {actor: 0 for actor in actors}
    frames = []
    wave = []
    for f in range(1, 151):
        sc.frame_set(f)

        def project(p):
            return world_to_camera_view(sc, sc.camera, p)

        for actor in actors:
            a = o[actor]
            mouth = o[actor + ".Mouth"]
            head = o[actor + ".Head"]
            p = project(head.matrix_world @ Vector((0, -0.685, 0.35)))
            visible[actor] += int(0.07 < p.x < 0.93 and 0.1 < p.y < 0.9 and p.z > 0)
            if actor == "Eli":
                frames.append(sc.camera.matrix_world.translation.copy())
                check(0.18 < p.x < 0.82 and 0.18 < p.y < 0.82, f"face {f}")
                if 82 <= f <= 117:
                    hand = project(
                        o["Eli.Shoulder.R"].matrix_world @ Vector((0, 0, -1.89))
                    )
                    wave.append(hand.x)
                    check(0.07 < hand.x < 0.93 and 0.1 < hand.y < 0.9, f"wave {f}")
            check(tuple(mouth.scale) == (1.0, 1.0, 1.0), "mouth")
            blinks[actor] += int(o[actor + ".Eye.R"].scale.z < 0.26)
            grounded = False
            for side in ("R", "L"):
                foot = o[actor + ".Foot." + side]
                sole = min(foot.children, key=lambda x: x.location.z)
                bottom = min(
                    sole.matrix_world[2].dot(v.co.to_4d()) for v in sole.data.vertices
                )
                low = min(low, bottom)
                check(bottom >= -1e-5, f"floor {f} {actor} {bottom}")
                point = foot.matrix_world.translation.copy()
                index = (actor, side)
                if abs(point.z / a.scale.x - 0.372) < 0.00001:
                    grounded = True
                    if index in contacts:
                        worst = max(worst, (point - contacts[index]).length)
                    else:
                        contacts[index] = point
                        planted[actor] += 1
                else:
                    contacts.pop(index, None)
                arm = next(
                    c
                    for c in o[actor + ".Shoulder." + side].children
                    if "Arm" in c.name
                )
                geom = tree(arm)
                check(
                    not any(geom.overlap(pole) for pole in poles),
                    f"pole {actor} {f} {side}",
                )
            check(grounded, f"stance {f}")
    check(worst < 0.0001 and min(planted.values()) >= 6, "foot lock")
    check(min(blinks.values()) >= 2 and min(visible.values()) >= 10, "faces")
    check(
        max((a - b).length for a, b in itertools.pairwise(frames)) < 0.55, "camera jump"
    )
    return {
        "scene_sha256": eli.sha(path),
        "rig_sha256": eli.sha(eli.rig_source()),
        "visual_standard": eli.STYLE,
        "frames": 150,
        "fps": 30,
        "renderer": "optix",
        "duration": 5,
        "contact_count": planted,
        "max_planted_drift": worst,
        "min_sole_z": low,
        "closed_eye_frames": blinks,
        "projected_face_frames": visible,
        "wave_center_x": [min(wave), max(wave)],
        "unchanged_source_geometry_and_shaders": True,
        "closed_mouths": True,
        "rendered": False,
    }


path = Path(sys.argv[-2]).resolve()
report = audit(path)
print(report)
with Path(sys.argv[-1]).open("w") as stream:
    json.dump(report, stream, indent=2)
    stream.write("\n")
