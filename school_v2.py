"""Ny koreografi på originalets School.blend, med orörda modeller."""

import bpy as b
from math import sin, cos, pi
from mathutils import Vector, Euler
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


# Bildrutor är ettbaserade. Styr blicken separat från huvudets trögare rörelse.
def track(t, *points):
    """Kubisk interpolering utan översläng mellan spelade poser."""
    if t <= points[0][0]:
        return points[0][1]
    if t >= points[-1][0]:
        return points[-1][1]

    def velocity(i):
        if i == 0 or i == len(points) - 1:
            return 0
        a, m, z = points[i - 1 : i + 2]
        v = (m[1] - a[1]) / (m[0] - a[0])
        w = (z[1] - m[1]) / (z[0] - m[0])
        return 2 * v * w / (v + w) if v * w > 0 else 0

    i = next(i for i, pt in enumerate(points) if pt[0] >= t)
    a, x = points[i - 1]
    z, y = points[i]
    u = (t - a) / (z - a)
    return (
        x
        + (y - x) * smooth(t, a, z)
        + (z - a) * u * (1 - u) * ((1 - u) * velocity(i - 1) - u * velocity(i))
    )


class Eyes:
    def __init__(self, head):
        self.parts = []
        self.brows = []
        for o in head.children:
            if o.type == "MESH" and o.location.y < -0.65 and 0 < o.location.z < 0.12:
                self.parts.append((o, o.location.copy(), o.scale.copy()))
            if o.type == "CURVE":
                center = o.data.splines[0].bezier_points[1].co.copy()
                if center.y < -0.67:
                    self.brows.append((o, center))
        assert len(self.parts) == 6 and len(self.brows) in (2, 4)

    def act(self, gaze, up, opening, lift, tilt, asym):
        for o, base, size in self.parts:
            side = 1 if base.x > 0 else -1
            o.location = base
            if base.y < -0.68:
                o.location.x = side * 0.30 + gaze - (0.035 if base.y < -0.71 else 0)
                o.location.z += up
            o.location.z = 0.043 + opening * (o.location.z - 0.043)
            o.scale.z = size.z * opening
            keys(o, "location", "scale")
        for o, c in self.brows:
            side = 1 if c.x > 0 else -1
            lash = abs(c.x) > 0.4
            o.rotation_euler.y = 0 if lash else side * tilt
            o.location = c - o.rotation_euler.to_matrix() @ c
            o.location.z += 0.13 * (opening - 1) if lash else lift + side * asym
            keys(o, "location", "rotation_euler")


def face(i):
    if i == 0:
        horizontal = track(
            f,
            (1, 0.06),
            (20, 0.018),
            (37, -0.017),
            (53, -0.01),
            (56, 0.066),
            (104, 0.063),
            (115, 0.015),
            (122, 0.067),
        )
        up = track(
            f,
            (1, 0.014),
            (13, 0.05),
            (48, 0.046),
            (64, 0.05),
            (96, 0.03),
            (110, 0),
            (129, 0.038),
            (147, 0.015),
        )
        raised = track(
            f,
            (1, 0.96),
            (20, 1.05),
            (35, 1.32),
            (40, 0.76),
            (49, 1.32),
            (71, 1),
            (94, 1.24),
            (110, 0.73),
            (123, 1.08),
            (135, 0.69),
            (150, 0.83),
        )
        blinks = [(17, 2.2), (43, 3.8), (102, 2.4), (133, 3)]
        asym = -0.095 * smooth(f, 96, 109)
    else:
        horizontal = track(
            f,
            (1, -0.078),
            (56, -0.075),
            (72, -0.028),
            (85, 0.026),
            (102, 0.016),
            (108, -0.079),
            (132, -0.08),
            (136, 0.002),
        )
        up = track(
            f,
            (1, 0.03),
            (18, 0.06),
            (40, -0.008),
            (60, 0.061),
            (92, 0.058),
            (101, 0.063),
            (108, 0),
            (128, 0.014),
            (138, -0.008),
        )
        raised = track(
            f,
            (1, 1.07),
            (26, 0.73),
            (55, 1.06),
            (82, 1.23),
            (88, 1.03),
            (98, 1.23),
            (111, 0.77),
            (124, 0.61),
            (139, 1.15),
            (150, 1.08),
        )
        blinks = [(21, 2.4), (91, 4.2), (127, 2.7)]
        asym = 0.097 * bump(f, 119, 15)
    close = max(bump(f, t, width) for t, width in blinks)
    eyes[i].act(
        horizontal,
        up,
        raised * (1 - 0.955 * close),
        0.28 * (raised - 1) - 0.116 * close,
        0.44 * close + 0.53 * (1 - raised),
        asym,
    )


def pose(i):
    root, body, head, arms, legs = players[i]
    d = 2 * i - 1
    # Fötterna landar vid olika tider. Höften tar vikten innan armarna stannar.
    land = 16 + 3 * i
    air = arc(f, -4 + i, land)
    load = bump(f, land + 2, 6)
    impact = 90 if i else 42
    brace = bump(f, impact - 5, 10)
    down = bump(f, impact + 2, 4.6)
    back = bump(f, impact + 8, 7.5)
    settle = bump(f, impact + 15, 7)
    reach = bump(f, 6 + i * 2, 11)
    flail = bump(f, impact + 7, 9)
    breath = sin(f * 0.135 + i) * 0.024
    root.location.z = 0.88 * air
    for j, leg in enumerate(legs):
        leg.rotation_euler.x = air * (0.82 if j == i else -0.61)
        keys(leg, "rotation_euler")
    # Förskjut överkropp, nacke och händer ett par rutor i förhållande till varandra.
    body.location.z = (
        2.04 - 0.14 * load - 0.09 * brace - 0.23 * down + 0.049 * back + breath
    )
    body.rotation_euler.x = (
        0.27 * load
        - 0.12 * reach
        - 0.17 * brace
        + 0.39 * down
        - 0.15 * back
        + 0.08 * settle
        + breath
    )
    body.rotation_euler.y = d * (
        -0.18 * reach + 0.12 * load + 0.11 * down - 0.16 * back + 0.035 * settle
    )
    body.rotation_euler.z = d * (0.26 * smooth(f, 7, 23) - 0.075 * flail)
    head.rotation_euler.x = track(
        f,
        (1, -0.04),
        (12, -0.23),
        (land + 2, 0.06),
        (land + 10, -0.18),
        (impact - 4, -0.31),
        (impact + 3, 0.32),
        (impact + 9, -0.22),
        (impact + 16, 0.035),
        (impact + 23, -0.085),
    )
    head.rotation_euler.y = d * (0.18 * brace - 0.22 * down + 0.12 * back) + 0.04 * sin(
        f * 0.16 + i
    )
    head.rotation_euler.z = d * (0.39 - 0.16 * reach + 0.14 * brace + 0.085 * down)
    inside = arms[1 - i]
    outside = arms[i]
    inside.rotation_euler = (
        -0.18 - 1.85 * reach - 0.58 * load - 0.55 * brace - 0.94 * flail,
        d * (0.13 + 0.42 * flail),
        0,
    )
    outside.rotation_euler = (
        -0.17 + 0.54 * air - 0.43 * load - 0.12 * flail,
        -d * (0.16 + 0.86 * air + 0.31 * brace + 1.98 * flail),
        0,
    )
    if i == 0:
        # Kim följer studsen, pekar ut munkens nya plats och viker sig av skratt.
        point = track(
            f,
            (56, 0),
            (68, 0.23),
            (82, 0.04),
            (98, 0.13),
            (106, 1),
            (113, 0.89),
            (122, 1),
            (150, 0.67),
        )
        laugh = bump(f, 127, 7) + 0.77 * bump(f, 139, 7)
        body.rotation_euler.x += 0.26 * laugh
        body.rotation_euler.y += 0.14 * point
        body.rotation_euler.z += 0.16 * smooth(f, 55, 72)
        inside.rotation_euler.x -= 1.69 * point
        outside.rotation_euler.y += 0.51 * point + 0.32 * laugh
        head.rotation_euler.x += 0.2 * laugh - 0.21 * bump(f, 69, 14)
        head.rotation_euler.z += 0.52 * smooth(f, 51, 65) - 0.24 * smooth(f, 112, 126)
    else:
        # Rio försöker fånga munken, stelnar och kastar en blick rakt i kameran.
        catch = bump(f, 76, 15)
        deadpan = smooth(f, 128, 141)
        inside.rotation_euler.x -= 1.77 * catch
        outside.rotation_euler.y -= 0.53 * catch
        body.rotation_euler.z += 0.24 * deadpan
        body.rotation_euler.y -= 0.15 * bump(f, 119, 13)
        head.rotation_euler.z += track(
            f,
            (25, 0),
            (51, -0.47),
            (65, -0.27),
            (82, 0.05),
            (102, 0.04),
            (117, -0.47),
            (127, -0.48),
            (140, 0.043),
            (150, 0.02),
        )
        head.rotation_euler.y += 0.14 * bump(f, 118, 12)
        head.rotation_euler.x += 0.13 * deadpan
        outside.rotation_euler.y -= 0.72 * bump(f, 110, 12)
    # Händerna släpar efter skuldran, framför allt när armarna faller tillbaka.
    follow = bump(f, impact + 12, 9)
    inside.rotation_euler.z = d * (0.26 * follow - 0.12 * reach + 0.12 * load)
    outside.rotation_euler.x += 0.46 * bump(f, impact + 4, 5) - 0.58 * follow
    outside.rotation_euler.z = -d * (0.34 * follow + 0.15 * reach)
    keys(root, "location")
    keys(body, "location", "rotation_euler")
    for o in [head, *arms]:
        keys(o, "rotation_euler")
    face(i)


def donut():
    # Lås kastens ändpunkter i världsrummet, oberoende av huvudena under flykten.
    kim = contacts[42]
    rio = contacts[90]
    if f <= 42:
        u = (f - 1) / 41
        pos = Vector((0.12, -1.15, 5.08)).lerp(kim, u)
        pos.z += 2.08 * arc(f, 1, 42)
    elif f < 90:
        u = (f - 42) / 48
        pos = kim.lerp(rio, u)
        pos.z += 2.46 * arc(f, 42, 90)
    else:
        h = players[1][2]
        pos = h.matrix_world @ Vector((0, -0.055, 1.30))
        pos.z += 0.48 * arc(f, 90, 101) + 0.127 * arc(f, 101, 108)
    pastry.location = pos
    # Rotera kring munkens egen axel så att glasyren vänder sig mot kameran vid träffen.
    spin = 1 - smooth(f, 74, 90)
    face_angle = 1.28 * spin + 0.14 + 0.29 * sin(f * 0.55) * bump(f, 96, 16)
    lean = track(
        f,
        (1, -0.38),
        (23, 0.98),
        (42, -0.22),
        (66, -1.23),
        (84, 0.12),
        (104, -0.27),
        (116, -0.14),
    )
    turn = Euler((face_angle, lean, 0.06)).to_quaternion()
    turn.rotate(Euler((0, 0, 0.13 * sin(f * 0.16))))
    roll = Euler((0, 0, 0.108 * min(f, 98))).to_quaternion()
    pastry.rotation_mode = "QUATERNION"
    pastry.rotation_quaternion = turn @ roll
    keys(pastry, "location", "rotation_quaternion")


def shot():
    # Kameran håller kvar båda nedslagen och byter först när blicken leds vidare.
    if f < 28:
        u = smooth(f, 0, 29)
        view = (1.3 - 2.36 * u, -14.58 + 1.02 * u, 7.7 - 2.25 * u)
        target = (-0.3 * u, 0, 3.76 + 0.32 * u)
        roll = 0.12 - 0.16 * u
        lens = 34
    elif f < 48:
        u = smooth(f, 30, 51)
        view = (-2.45 + 1.4 * u, -9.6 + 0.7 * u, 5.68)
        target = (-1.95 + 0.34 * u, 0, 5.57 - 0.47 * u)
        roll = -0.093 + 0.13 * u
        lens = 46 + 6 * u
    elif f < 78:
        u = smooth(f, 48, 81)
        view = (2.25 - 4.25 * u, -13.75, 3.55 + 0.46 * u)
        target = (-0.36 + 0.72 * u, 0, 5.29)
        roll = 0.092 - 0.18 * u
        lens = 36
    elif f < 113:
        u = smooth(f, 78, 111)
        view = (2.62 - 1.33 * u, -9.52 + 0.71 * u, 6.31)
        target = (1.87 - 0.13 * u, 0, 5.76 - 0.89 * u)
        roll = 0.073 - 0.09 * u
        lens = 46 + 5 * u
    else:
        u = smooth(f, 113, 149)
        view = (1.35 - 0.89 * u, -12.7 + 1.28 * u, 5.36)
        target = (0.08 + 0.015 * u, 0, 4.29)
        roll = -0.048 + 0.048 * u
        lens = 37
    impact = bump(f, 43, 2.75) + bump(f, 91, 3)
    target = Vector(target)
    target.z -= 0.18 * impact
    cam.location = view
    axis = target - cam.location
    cam.rotation_euler = axis.to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler.rotate_axis("Z", roll + 0.026 * impact)
    cam.data.lens = lens + 1.3 * impact
    cam.data.dof.focus_distance = axis.length
    keys(cam, "location", "rotation_euler")
    keys(cam.data, "lens", "dof.focus_distance")


players = [rig("Kim"), rig("Rio")]
eyes = [Eyes(player[2]) for player in players]
for obj in [*sc.objects, cam.data]:
    if obj.animation_data:
        obj.animation_data_clear()
sc.timeline_markers.clear()
for at, name in [
    (1, "Duell"),
    (28, "Kim"),
    (42, "Första träffen"),
    (48, "Retur"),
    (78, "Rio"),
    (90, "Andra träffen"),
    (113, "Slutblick"),
]:
    sc.timeline_markers.new(name, frame=at)
contacts = {}
for f in range(1, 151):
    for i in range(2):
        pose(i)
    shot()
    if f in (42, 90):
        b.context.view_layer.update()
        idx = int(f == 90)
        contacts[f] = players[idx][2].matrix_world @ Vector(
            (0, -0.055, 1.30 if idx else 1.53)
        )
for f in range(1, 151):
    sc.frame_set(f)
    donut()
sc.cycles.samples = 6
sc.frame_set(1)
sc.render.filepath = "//frames/"
b.ops.wm.save_as_mainfile(filepath=str(out / "School-v2.blend"), compress=True)
