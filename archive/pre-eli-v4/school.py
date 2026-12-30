"""Animera de sparade modellerna i Town-2.blend."""

import bpy as b
from math import sin, cos, pi
from mathutils import Vector
from pathlib import Path
import sys

sc = b.context.scene
cam = sc.camera
out = Path(sys.argv[-1]).resolve()
out.mkdir(parents=True, exist_ok=True)
(pastry,) = [
    o
    for o in sc.objects
    if not o.parent and o.type == "EMPTY" and o.name not in ("Kim", "Rio")
]


def rig(name):
    root = sc.objects[name]
    left, body, right = sorted(root.children, key=lambda x: x.location.x)
    a, head, c = sorted(
        [o for o in body.children if o.type == "EMPTY"], key=lambda x: x.location.x
    )
    return root, body, head, [a, c], [left, right]


def smooth(t, a, z):
    x = min(1, max(0, (t - a) / (z - a)))
    return x * x * (3 - 2 * x)


def arc(t, a, z):
    x = min(1, max(0, (t - a) / (z - a)))
    return 4 * x * (1 - x)


def bump(t, peak, width):
    return smooth(t, peak - width, peak) * (1 - smooth(t, peak, peak + width))


def keys(obj, *attrs):
    for attr in attrs:
        obj.keyframe_insert(attr, frame=f)


players = [rig("Kim"), rig("Rio")]
sc.frame_start = 1
sc.frame_end = 150
sc.render.fps = 30
sc.cycles.samples = 5
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
sc.render.resolution_percentage = 100
assert (sc.render.resolution_x, sc.render.resolution_y) == (540, 960)
for f in range(1, 151):
    t = (f - 1) / 30
    leap = arc(t, -0.16, 0.65)
    recoil = bump(t, 0.78, 0.26)
    hit = bump(t, 1.63, 0.32)
    duck = bump(t, 3.25, 0.35)
    reveal = smooth(t, 3.5, 4.2)
    for i, (root, body, h, arms, legs) in enumerate(players):
        d = 2 * i - 1
        jump = leap + (0 if i else 0.64 * arc(t, 1.18, 1.95))
        flail = bump(t, 2.1, 0.43) if not i else bump(t, 3.33, 0.53)
        root.location.z = 0.76 * jump
        root.rotation_euler.z = -d * (0.83 - 0.34 * reveal)
        body.rotation_euler = (
            0.06 * sin(5 * t + i) + 0.27 * recoil + 0.32 * duck * i,
            -d * (0.23 * leap - 0.26 * recoil - 0.18 * flail) + 0.05 * sin(6 * t + i),
            0.075 * sin(5 * t + i),
        )
        h.rotation_euler = (
            -0.08 * sin(4 * t + i) - 0.19 * duck * i + 0.15 * hit,
            d * (0.12 * sin(5 * t) + 0.21 * flail + 0.19 * reveal),
            d * (0.38 - 0.4 * reveal + 0.11 * cos(5 * t)),
        )
        inner = arms[1 - i]
        outer = arms[i]
        inner.rotation_euler = (
            -0.25
            - 1.6 * leap
            - 1.45 * bump(t, 1.31 + i * 0.94, 0.55)
            - 1.21 * reveal * (1 - i),
            d * (0.17 + 0.54 * flail),
            0,
        )
        outer.rotation_euler = (
            -0.2 - 0.34 * sin(t * 5 + i),
            -d * (0.18 + 0.79 * jump + 2.42 * flail + 0.74 * reveal * i),
            0,
        )
        legs[0].rotation_euler.x = 0.85 * jump
        legs[1].rotation_euler.x = -0.53 * jump
        keys(root, "location", "rotation_euler")
        for part in (body, h, *arms, *legs):
            keys(part, "rotation_euler")
    b.context.view_layer.update()
    # Tre kastbågar. Munken studsar på Kims hår och fastnar som en krona på Rio.
    kim, rio = [
        r[2].matrix_world @ Vector((0, 0, z)) for r, z in zip(players, [1.34, 1.39])
    ]
    if t < 1.6:
        u = (t + 0.16) / 1.76
        loc = Vector((0.37, -1.15, 4.84)).lerp(kim, u)
        loc.z += 2.38 * arc(t, -0.16, 1.6)
    elif t < 3.12:
        u = (t - 1.6) / 1.52
        loc = kim.lerp(rio, u)
        loc.z += 2.32 * arc(t, 1.6, 3.12)
    else:
        loc = rio
        loc.z += 0.41 * arc(t, 3.12, 3.48) + 0.09 * arc(t, 3.48, 3.72)
    pastry.location = loc
    spin = 1 - smooth(t, 2.55, 3.24)
    pastry.rotation_euler = (
        1.34 * spin + 0.11 * sin(t * 9),
        0.3 * cos(5 * t) * spin,
        4 * min(t, 3.12),
    )
    keys(pastry, "location", "rotation_euler")
    # Tre klipp, fyra tagningar.
    if f <= 32:
        view = (1.3 - 2 * t, -15.15 + t, 9.3 - 2 * t)
        target = (-0.3 * t, 0, 3.55)
        roll = 0.14 - 0.14 * t
        lens = 34
    elif f <= 60:
        u = (f - 33) / 28
        view = (-4.4 + 3 * u, -9.6, 6.8)
        target = (-1.73 + 0.54 * u, 0, 5.45)
        roll = -0.12 + 0.18 * u
        lens = 44
    elif f <= 110:
        u = (f - 61) / 50
        view = (2.8 - 4 * u, -15.4, 2.2 + 2 * u)
        target = (0, 0, 4.4 - 0.7 * u)
        roll = 0.09 - 0.18 * u
        lens = 34
    else:
        u = (f - 111) / 39
        view = (2.2 - 1.4 * u, -13.4 + 1.1 * u, 5.45)
        target = (0.16 + 0.10 * u, 0, 4.48)
        roll = -0.05 - 0.055 * u
        lens = 36
    cam.location = view
    axis = Vector(target) - cam.location
    cam.rotation_euler = axis.to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler.rotate_axis("Z", roll)
    cam.data.lens = lens
    keys(cam, "location", "rotation_euler")
    keys(cam.data, "lens")
sc.frame_set(1)
sc.render.filepath = "//frames/"
b.ops.wm.save_as_mainfile(filepath=str(out / "School.blend"), compress=True)
