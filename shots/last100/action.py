"""Performances in local V4 joint coordinates, sampled at 30 Hz."""

from math import sin, cos, pi, atan2, exp
import numpy as np
from mathutils import Vector, Matrix
from motion import curve, ease, gait
from eli_mouth import mouth_scale
from timeline import mouth_at
from story import talk

# x,y,yaw,first motion,frames per step,step count,step length
BLOCKING = {
    "Crowd": (-2.24, -3.65, 1.27, 0, 1, 0, 0),
    "Kai": (2.12, -3.54, -1.25, 0, 1, 0, 0),
    "Eli": (-4.52, 2.77, -0.06, 234, 17, 5, 0.65),
    "Prince": (6.31, 1.01, -0.36, 0, 1, 0, 0),
    "Bea": (0.32, 1.5, 0.19, 0, 1, 0, 0),
    "Jay": (-15.06, -9.6, pi / 2, -7, 15, 27, 0.73),
    "Rue": (-11.82, 0.38, 0.06, 18, 19, 10, 0.79),
}
MURMUR = {
    "Prince": [184, 199, 217, 243, 256, 269],
    "Bea": [171, 190, 204, 283, 298],
    "Rue": [168, 187],
    "Jay": [207, 223, 313, 321],
}
# Key buffers keep insertion linear in the number of frames.
channels = {}


def key(o, path, f, value):
    setattr(o, path, value)
    channels.setdefault((o, path), []).append(
        (
            f,
            tuple(value)
            if not isinstance(value, (bool, int, float))
            else (float(value),),
        )
    )


def flush():
    import bpy

    for (o, path), samples in channels.items():
        ad = o.animation_data_create()
        if not ad.action:
            ad.action = bpy.data.actions.new(name=o.name)
        for k in range(len(samples[0][1])):
            fc = ad.action.fcurves.new(data_path=path, index=k)
            pts = fc.keyframe_points
            pts.add(len(samples))
            pts.foreach_set("co", [v for f, values in samples for v in (f, values[k])])
            for point in pts:
                point.interpolation = (
                    "CONSTANT"
                    if path.startswith("hide_") or o.name.startswith("Title ")
                    else "LINEAR"
                )
            fc.update()
    channels.clear()


def pulse(f, stamps, width):
    return max((1 - ease(abs(f - a) / width) for a in stamps), default=0)


def expression(a, f, shock, brow, gaze, blink, viseme):
    for i, side in enumerate(("R", "L")):
        sign = i * 2 - 1
        eye = a["Eye." + side]
        key(eye, "scale", f, (1, 1, 0.2 * blink + 0.07 * (1 - blink)))
        key(eye, "location", f, (sign * 0.211, -0.738, 0.632 - 0.01 * blink))
        pupil = a["p" + side]
        key(
            pupil,
            "location",
            f,
            (sign * 0.211 + 0.035 * gaze[0], -0.75, 0.651 + 0.037 * gaze[1]),
        )
        key(
            pupil,
            "scale",
            f,
            (1 + shock * 0.22, 1, max(0.015, (1 - blink) * (1 + 0.52 * shock))),
        )
        key(
            a["b" + side],
            "location",
            f,
            (
                sign * 0.226,
                -0.711,
                0.808 + 0.079 * shock + 0.033 * brow + sign * 0.024 * shock,
            ),
        )
        key(a["b" + side], "rotation_euler", f, (0, sign * brow * 0.34, 0))
    key(a["Mouth"], "scale", f, viseme or (1, 1, 1))
    closed = not viseme or viseme[2] <= 0.265
    for part in a["inside"]:
        if f == 1 or part.hide_render != closed:
            key(part, "hide_render", f, closed)
            key(part, "hide_viewport", f, closed)


def legs(a, f, t, feet, sway, rise, offsets=None):
    for i, side in enumerate(("R", "L")):
        delta, lift, progress = feet[i]
        hip = a["Hip." + side]
        foot = a["Foot." + side]
        key(hip, "location", f, (i - 0.5, 0, 1.98 + 0.11 * lift))
        v = Vector((-sway, t - delta, -1.58 - rise + 0.055 * lift))
        if offsets:
            v.x += offsets[i][0]
            v.y += offsets[i][1]
        angle = atan2(v.y, -v.z)
        roll = atan2(-v.x, (v.y**2 + v.z**2) ** 0.5)
        rot = Matrix.Rotation(angle, 3, "X") @ Matrix.Rotation(roll, 3, "Y")
        key(hip, "rotation_euler", f, rot.to_euler())
        key(foot, "location", f, rot.transposed() @ v)
        key(
            foot,
            "rotation_euler",
            f,
            (
                rot.transposed()
                @ Matrix.Rotation(0.1 * lift * cos(pi * progress), 3, "X")
            ).to_euler(),
        )


def collapse(a, f, dt):
    # Rotation about the heels with accelerating mass, late head, loose limbs,
    # impact compression and two damped rebounds. Contact solved on actual meshes.
    fall = min(1, dt / 17)
    hit = max(0, dt - 17)
    decay = exp(-hit / 5.6)
    bounce = abs(sin(hit * 0.54)) * decay
    angle = -1.52 * fall**1.79 + 0.15 * bounce
    key(a["root"], "rotation_euler", f, (angle, -0.09 * fall, 1.27 + 0.11 * fall))
    for i, side in enumerate(("R", "L")):
        sign = i * 2 - 1
        kick = curve(
            dt, (0, 0), (7, 0.28), (17, 0.72), (21, 0.33), (28, 0.09), (37, 0.02)
        )
        key(
            a["Hip." + side],
            "rotation_euler",
            f,
            (-kick * (0.45 if i else 1), -0.115 * sign * fall, 0.05 * fall),
        )
        key(a["Foot." + side], "rotation_euler", f, (0.28 * kick * sign, 0, 0))
        key(
            a["Shoulder." + side],
            "rotation_euler",
            f,
            (
                curve(
                    dt,
                    (0, -0.96 if not i else -0.39),
                    (8, -1.35),
                    (17, -0.22),
                    (21, -0.57),
                    (32, -0.13),
                )
                - 0.14 * bounce,
                -sign
                * curve(dt, (0, 0.13), (10, 1.18), (17, 0.68), (25, 0.97), (33, 0.88)),
                0,
            ),
        )
    key(
        a["Torso"],
        "rotation_euler",
        f,
        (
            curve(dt, (0, 0.19), (6, 0.32), (14, 0.12), (18, -0.03), (28, 0.015)),
            0,
            0.045 * fall,
        ),
    )
    key(
        a["Head"],
        "rotation_euler",
        f,
        (
            curve(dt, (0, 0.05), (10, 0.25), (16, 0.19), (19, -0.02), (28, 0.04)),
            0.12 * fall,
            -0.31 * fall,
        ),
    )
    return bounce


def surface(a):
    data = []
    for o in a["root"].children_recursive:
        if o.type != "MESH" or o.hide_render:
            continue
        vs = np.empty(3 * len(o.data.vertices), dtype="f")
        o.data.vertices.foreach_get("co", vs)
        data.append((o, vs.reshape((-1, 3))))
    return data


def contact(a):
    mats = {}

    def matrix(o):
        if o not in mats:
            m = o.matrix_basis.copy()
            if o.parent:
                m = matrix(o.parent) @ o.matrix_parent_inverse @ m
            mats[o] = m
        return mats[o]

    def low(o, v):
        row = matrix(o)[2]
        return row[3] + (v @ np.asarray(row[:3], dtype="f")).min()

    return min(low(o, v) for o, v in a["surface"])


def perform(a, name, f, plan):
    x, y, yaw, start, period, n, stride = BLOCKING[name]
    idx = list(BLOCKING).index(name)
    events = plan["meme"]
    dt = f - events[-1]
    reaction = curve(dt, (0, 0), (7, 0.8), (17, 1), (32, 0.68), (86, 0.24), (191, 0))
    t = (f - start) / period
    if n:
        if name in ("Jay", "Rue"):
            # Hold a two-foot stance to watch the fall, then resume.
            stop = 6
            if t <= stop:
                d, feet, moving = gait(t, stop, stride)
            else:
                t = max(0, t - stop - 44 / period)
                d, feet, moving = gait(t, n - stop, stride)
                offset = (stop - 1) * stride
                d += offset
                feet = [(v + offset, l, p) for v, l, p in feet]
        else:
            d, feet, moving = gait(t, n, stride)
    else:
        d = 0
        feet = [(0, 0, 0)] * 2
        moving = 0
    phase = t * pi
    sway = 0.063 * sin(phase) * moving
    if not moving:
        sway = 0.028 * sin(0.078 * f + idx)
    rise = 0.096 + (0.052 * sin(phase) ** 2 - 0.024) * moving
    rot = Matrix.Rotation(yaw, 3, "Z")
    root = a["root"]
    root.rotation_euler.z = yaw
    if name == "Kai" and 8 <= dt < 45:
        sway = 0.028 * sin(0.078 * (events[-1] + 8) + idx)
    loc = (
        Vector((x, y, 0.006)) + (rot @ Vector((sway, -d, rise - 0.028))) * root.scale.x
    )
    speech = MURMUR.get(name, [])
    speaking = talk(f, speech)
    emphasis = pulse(f, [e + 2 for e in speech], 6)
    shock = 0.55 * reaction
    brow = 0.14 + shock
    gaze = (-0.65 * reaction, 0)
    head = [
        0.018 * cos(0.109 * f + idx),
        0.054 * sin(0.086 * f + idx),
        -0.42 * reaction + 0.12 * sin(0.05 * f + idx),
    ]
    torso = [0.042 * moving, -0.037 * moving * sin(phase), 0.064 * cos(phase) * moving]
    arms = [
        [
            sign * 0.27 * cos(phase - 0.24) * moving - 0.02 * sin(0.12 * f + idx),
            -sign * 0.072,
            0,
        ]
        for sign in (-1, 1)
    ]
    viseme = (0.9, 1, 0.47 + 0.52 * emphasis) if speaking else None
    blinks = [19 + idx * 9, 88 + idx * 7, 188 + idx * 5, 294 + idx * 6, 423 + idx * 3]
    if name == "Crowd":
        deflection = pulse(f, [e + 2 for e in events], 5)
        lunge = curve(
            f,
            (1, 0.03),
            (13, 0.18),
            (26, 0.04),
            (44, 0.22),
            (69, 0.11),
            (84, 0.01),
            (105, 0.23),
        )
        torso = [lunge, -0.038, 0.06 * sin(f * 0.14)]
        head = [
            -0.08 + 0.10 * deflection,
            -0.10 * sin(f * 0.113),
            -0.22 + 0.09 * cos(0.16 * f),
        ]
        arms[0] = [
            curve(
                f,
                (1, -0.38),
                (10, -1.01),
                (29, -0.16),
                (41, -1.48),
                (56, -1.13),
                (67, -0.63),
                (85, -0.22),
                (96, -1.35),
                (107, -0.99),
            ),
            0.09,
            0.07,
        ]
        arms[1] = [
            -0.33 - 0.58 * pulse(f, [17, 48, 69, 96], 12),
            -0.19 - 0.35 * deflection,
            0,
        ]
        shock = 0.69 * reaction
        brow = -0.76 - 0.34 * deflection
        gaze = (0.73, 0)
        line = dict(speaker=name, start=0, end=3.96, mouth=plan["mouth"])
        sec = (f - 0.5) / 30
        viseme = mouth_scale([line], name, sec) if mouth_at(line, sec) else None
        blinks = [34, 80, 124]
    elif name == "Kai":
        q = min(dt, 8) if dt < 45 else dt
        shock = curve(q, (0, 0), (7, 1), (50, 1), (89, 0.55), (341, 0.3))
        head = [0.032 + 0.33 * shock, -0.18 * shock, 0.16 + 0.15 * shock]
        torso = [-0.125 * shock, -0.048 * shock, 0]
        arms[1] = [-0.1 - 0.55 * shock, -0.093 - 0.22 * shock, 0]
        arms[0] = [-0.17 - 0.38 * shock, 0.09 + 0.34 * shock, 0]
        gaze = (-0.65, -shock)
        brow = 0.57 * shock
        blinks = [27, 86, 163, 236, 362]
    elif name == "Eli":
        look = curve(
            f,
            (1, 0),
            (109, 0),
            (129, 0.87),
            (167, 0.74),
            (342, 0.89),
            (362, 1),
            (379, 0),
        )
        lift = curve(f, (359, 0), (374, 1), (394, 0.79), (404, 0))
        shock = curve(
            f,
            (110, 0),
            (129, 0.57),
            (266, 0.3),
            (340, 0.47),
            (364, 0.68),
            (377, 1),
            (450, 0.95),
        )
        head = [
            0.40 * look - 0.20 * lift + 0.043 * sin(0.094 * f),
            -0.128 * look + 0.055 * lift,
            -0.31 * look + 0.12 * lift,
        ]
        torso[0] += 0.09 * look - 0.11 * lift
        gaze = (-0.7 * look, 0.94 * lift - 0.80 * look)
        brow = shock * 0.91
        reach = curve(
            f, (344, 0), (360, 0.2), (381, 0.92), (391, 1), (425, 0.82), (450, 0.9)
        )
        arms[1] = [-0.08 - 0.98 * reach, -0.065 + 0.27 * reach, -0.44 * reach]
        arms[0][0] -= 0.21 * reach
        blinks = [23, 99, 157, 253, 351, 369, 412]
    elif name == "Prince":
        pomp = curve(f, (226, 0), (246, 1), (277, 0.67), (294, 0))
        head = [-0.13 * pomp + 0.15 * emphasis, 0.1 * pomp, -0.19 + 0.45 * pomp]
        arms[0] = [-0.06 - 0.94 * pomp - 0.48 * emphasis, 0.08 + 0.42 * pomp, 0.05]
        arms[1] = [-0.068 - 0.54 * pomp, -0.08 - 0.36 * emphasis, 0]
        gaze = (0.74 * pomp, 0.2)
        brow = -0.75 * pomp
        shock = 0.3 * emphasis
    else:
        arms[idx % 2][0] -= reaction * 0.83 + emphasis * 0.65
        head[0] += 0.25 * reaction + 0.08 * emphasis
        head[2] += (0.72 if name == "Jay" else -0.36) * reaction
    blink = pulse(f, blinks, 3.8)
    if name == "Crowd" and dt > 16:
        blink = 1
    if name == "Kai" and 8 <= dt < 45:
        blink = 0
    expression(a, f, shock, brow, gaze, blink, viseme)
    if name == "Crowd" and dt >= 0:
        root.location = Vector((x, y, 0))
        bounce = collapse(a, f, dt)
        loc = root.location.copy()
        loc.z = 0.009 - contact(a) + 0.246 * bounce
    else:
        legs(a, f, d, feet, sway, rise)
        key(a["Torso"], "rotation_euler", f, torso)
        key(a["Head"], "rotation_euler", f, head)
        for side, arm in zip(("R", "L"), arms):
            key(a["Shoulder." + side], "rotation_euler", f, arm)
        if name == "Crowd":
            key(root, "rotation_euler", f, (0, 0, yaw))
    key(root, "location", f, loc)
