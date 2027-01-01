"""Acting, props and camera blocking in one V4 scene. Never animate to an offscreen voice."""

from math import pi, sin, cos, exp
from bisect import bisect_right
from mathutils import Vector, Matrix
from world import *
from action import key, pulse, legs, expression
from camera import CAM, W, H
from motion import curve, ease, gait
from eli_mouth import mouth_scale
from timeline import mouth_at
from script import frame, CUTS, TRANSFERS

P = {}


def prop(name):
    P[name] = add(name, None, None, (0, 0, -100))
    return P[name]


def props(A):
    lip = A["Eli"]["lip"]
    smile = lip.copy()
    smile.data = lip.data.copy()
    sc.collection.objects.link(smile)
    for k, point in enumerate(smile.data.splines[0].bezier_points):
        point.co.z += 0.044 if k != 1 else -0.012
        point.handle_left_type = point.handle_right_type = "AUTO"
    for at, on in [
        (1, False),
        (frame(29.17), True),
        (frame(30), False),
        (frame(102.46), True),
        (frame(105), False),
    ]:
        for path in ("hide_render", "hide_viewport"):
            key(lip, path, at, on)
            key(smile, path, at, not on)
    p = prop("Phone")
    box(0, 0, 0, 1.58, 0.22, 2.77, "141a29", 0.11, p=p)
    box(0, -0.125, 0, 1.4, 0.045, 2.52, "fff3cf", 0.021, p=p)
    box(0, -0.16, 0.85, 1.35, 0.04, 0.5, "293754", p=p)
    sign("MESSAGES", 0, -0.19, 0.86, 0.177, p=p)
    for i, txt in enumerate(["MOM IS IN", "THE HOSPITAL.", "HURRY."]):
        sign(
            txt,
            0,
            -0.19,
            0.31 - i * 0.287,
            0.162 if i < 2 else 0.21,
            INKBLUE if i < 2 else RED,
            p,
        )
    orb(0, -0.155, -0.95, 0.28, 0.05, 0.28, AQUA, p)
    p = prop("Chart")
    box(0, 0, 0, 4.52, 0.23, 5.25, "a84b37", 0.11, p=p)
    box(0, -0.13, 0, 4.26, 0.045, 4.99, "fff8df", p=p)
    box(0, -0.19, 2.25, 1.87, 0.15, 0.37, INKBLUE, p=p)
    box(0, -0.17, 1.34, 4.13, 0.061, 0.91, "1e5066", p=p)
    for i, txt in enumerate(
        [
            "ELI — EMERGENCY TRANSFUSION",
            "AGE: NEWBORN",
            "ORIGINAL WORD COUNT: 0",
            "DONOR: MOTHER",
            "WORDS RECEIVED: 5,000,000",
        ]
    ):
        sign(
            txt,
            0,
            -0.234,
            [1.34, 0.45, -0.08, -0.74, -1.34][i],
            [0.218, 0.33, 0.278, 0.369, 0.246][i],
            [WHITE, INKBLUE, INKBLUE, RED, "0c625b"][i],
            p,
        )
    p = prop("Note")
    box(0, 0, 0, 2.98, 0.12, 1.66, "ffed98", p=p)
    sign("GO GET EM,", 0, -0.078, 0.25, 0.35, INKBLUE, p)
    sign("ELI!", 0, -0.078, -0.27, 0.48, RED, p, rot=(pi / 2, -0.12, 0))
    p = prop("Console")
    box(0, 0, 1.95, 2.65, 1.3, 3.91, "215072", 0.27, p=p)
    box(0, 0, 0.24, 3.55, 1.76, 0.49, "203045", 0.14, p=p)
    box(0, -0.13, 3.21, 3.36, 1.23, 2.46, "fcfffb", 0.21, p=p)
    box(0, -0.77, 3.25, 3.05, 0.14, 2.17, "112345", 0.061, p=p)
    sign("WORD TRANSFER", 0, -0.86, 3.96, 0.29, "78fff3", p)
    box(0, -0.86, 2.61, 2.46, 0.125, 0.51, AQUA, p=p)
    sign("CONFIRM", 0, -0.94, 2.61, 0.305, WHITE, p)
    for j in [-1, 1]:
        box(j * 0.98, -0.667, 1.14, 0.11, 0.14, 1.47, "5affdc", p=p)
        orb(j * 1.52, 0, 4.48, 0.33, 0.33, 0.33, "ff9256", p)
    for n, txt in [
        ("Blank", "—"),
        ("99", "99"),
        ("Done", "SENT"),
        ("Big", "1,000,000"),
        ("Birth", "5,000,000"),
    ]:
        P[n] = sign(txt, 0, 0, 0, 0.66 if n not in ("Big", "Birth") else 0.462, GOLD)
    for j in range(13):
        P["spark" + str(j)] = orb(
            0, 0, -100, 0.135, 0.135, 0.135, GOLD if j % 2 else "2efee3"
        )
    for j in [-1, 1]:
        P[str(j)] = orb(0, 0, -100, 0.089, 0.056, 0.158, "73d4f7")
    p = prop("Football")
    orb(0, 0, 0, 1.2, 1.2, 1.2, WHITE, p)
    for j in range(7):
        orb(0.49 * cos(j), -0.29, 0.49 * sin(j), 0.29, 0.29, 0.29, INKBLUE, p)
    orb(0, -0.567, 0, 0.38, 0.155, 0.38, INKBLUE, p)
    # Back of the block, beyond the junction visible in the crane shot
    for i in range(-6, 7):
        tree(i * 4.82, 14 + sin(i) * 1.5, 0.9 + 0.17 * (i % 3))
    for j, x in enumerate((-11.92, 12)):
        for y in range(7, 25, 4):
            box(x, y, 0.012, 0.17, 2, 0.024, WHITE, 0)
    for x in (-5.85, 4.42):
        for j in range(6):
            box(x + (j - 2.5) * 0.51, -13.7, 0.091, 0.47, 1.88, 0.18, "f2ddba", 0.02)
    for n in ("Eli", "Mother"):
        # The sleeping/newborn and childhood versions share the same rig and outfit.
        A[n]["root"]["flashback_scale"] = 0.3 if n == "Eli" else 1.0


starts = [k for k, _ in CUTS]


def pose_for_frame(A, f, plan, active):
    """Reuse the same V4 stance, gait, face and speech controls on other sets."""
    t = (f - 1) / 30

    def pose(
        n,
        x,
        y,
        yaw=0,
        head=(0, 0, 0),
        arms=(0, 0),
        wide=(0.072, 0.072),
        turn=(0, 0),
        weight=0,
        shock=0,
        brow=0.12,
        gaze=(0, 0),
        walk=None,
        travel=None,
        scale=1,
        z=0,
        tilt=0,
        twist=0,
        wink=0,
    ):
        a = A[n]
        active.append(n)
        root = a["root"]
        size = a["size"] * scale
        idx = list(A).index(n)
        phase = idx * 1.84 + t * (1.85 + idx * 0.047)
        d = move = step = 0
        feet = [(0, 0, 0)] * 2
        if walk:
            at, rate, steps, length = walk
            step = (t - at) * rate
            d, feet, move = gait(step, steps, length)
        # Short steps in any direction, with each support foot fixed relative
        # to the floor, including the reverse steps away from the embrace.
        offsets = None
        if travel:
            at, duration, steps, dx, dy = travel
            step = (t - at) * steps / duration
            progress, targets, move = gait(step, steps, 1 / (steps - 1))
            x += dx * progress
            y += dy * progress
            stride = Matrix.Rotation(-yaw, 3, "Z") @ Vector((dx, dy, 0)) / size
            offsets = [stride * (distance - progress) for distance, _, _ in targets]
            feet = [(0, lift, p) for _, lift, p in targets]
        run = bool(walk and walk[1] > 3.7)
        sway = 0.041 * sin(phase) * (1 - move) + move * 0.066 * sin(pi * step) + weight
        rise = 0.096 + move * ((0.102 if run else 0.052) * sin(step * pi) ** 2 - 0.03)
        orient = Matrix.Rotation(yaw, 3, "Z")
        key(root, "scale", f, (size,) * 3)
        key(
            root,
            "location",
            f,
            Vector((x, y, z + 0.006))
            + orient @ Vector((sway, -d, rise - 0.028)) * size,
        )
        key(root, "rotation_euler", f, (0, 0, yaw))
        legs(a, f, d, feet, sway, rise, offsets)
        key(
            a["Torso"],
            "rotation_euler",
            f,
            (
                tilt + (0.21 if run else 0.042) * move,
                -0.025 * sin(phase) - 0.05 * weight,
                twist + 0.088 * move * cos(pi * step),
            ),
        )
        key(a["Torso"], "location", f, (0, 0, 2.10 + 0.014 * sin(phase * 1.66)))
        key(
            a["Head"],
            "rotation_euler",
            f,
            (
                head[0] + 0.023 * sin(phase * 1.9),
                head[1] + 0.025 * cos(phase),
                head[2] + 0.057 * sin(phase),
            ),
        )
        for j, r in enumerate(("R", "L")):
            sign = 2 * j - 1
            key(
                a["Shoulder." + r],
                "rotation_euler",
                f,
                (
                    arms[j]
                    + move * (0.82 if run else 0.32) * cos(pi * step - 0.18) * sign
                    + 0.026 * sin(phase + j),
                    -sign * wide[j],
                    turn[j],
                ),
            )
        blink = max(wink, 1 - ease(abs(((f + idx * 33) % (87 + idx * 4)) - 4) / 4))
        line = next(
            (
                k
                for k in plan["slots"]
                if k["role"] == n and k["start"] <= t < k["end"] and k.get("mouth")
            ),
            None,
        )
        vis = mouth_scale([line], n, t) if line and mouth_at(line, t) else None
        expression(a, f, shock, brow, gaze, blink, vis)

    return pose


def direct(A, f, plan):
    i = bisect_right(starts, f) - 1
    cut, title = CUTS[i]
    end = starts[i + 1] if i + 1 < len(starts) else 3601
    u = ease((f - cut) / (end - cut))
    t = (f - 1) / 30
    active = []
    placed = set()
    eye = aim = None

    def stage(name, pos, rot=(0, 0, 0), size=1):
        p = P[name]
        placed.add(name)
        key(p, "location", f, pos)
        key(p, "rotation_euler", f, rot)
        key(p, "scale", f, (size,) * 3)

    pose = pose_for_frame(A, f, plan, active)

    def point(n, bone, offset):
        a = A[n]
        return (
            a["root"].matrix_basis
            @ a["Torso"].matrix_basis
            @ a[bone].matrix_basis
            @ Vector(offset)
        )

    def hand(n, side):
        return point(n, "Shoulder." + side, (0, 0, -1.78))

    def cam(x, z, d, az=0, up=0, pan=0, y=0):
        nonlocal eye, aim
        aim = Vector((x, y, z))
        eye = aim + Vector((az + pan * u, -d, up))

    def ramp(a, b):
        return ease((t - a) / (b - a))

    def beat(at, width=0.25):
        return 1 - ease(abs(t - at) / width)

    wave = sin(t * 12)
    if t < 24.8:
        finger = ramp(19.73, 21.54) * (1 - ramp(22.04, 22.56))
        nod = sum(beat(k, 0.198) for k in (22.82, 23.24, 23.53, 23.88))
        confused = ramp(21.61, 23.84)
        pose(
            "Eli",
            116.88,
            -0.75,
            0.8,
            head=(0.27 * finger + 0.44 * nod, -0.11, -0.19),
            arms=(-0.12, -0.22 - 1.11 * finger),
            wide=(0.11, -0.25 * finger),
            turn=(0, 0.08),
            tilt=0.105 * finger + 0.11 * nod,
            shock=0.25 + 0.68 * nod,
            gaze=(0.64, -0.84 * finger),
            weight=0.097 * nod,
        )
        pose(
            "Cash",
            123.18,
            0.41,
            -0.94,
            head=(0.21 * finger, 0.32 * confused, 0.16),
            arms=(-0.66 * confused, -0.2 - 0.84 * confused),
            wide=(0.15, 0.12 + 0.66 * confused),
            brow=0.96 * confused,
            shock=confused,
            gaze=(-0.68, 0),
        )
        if title == "Lunch":
            cam(120, 3.45, 13.3 - 2 * u, 1, 0.65, -2)
        elif title == "Point":
            cam(118.63, 3.57, 6.65 - u, 1.61, 1.51, -0.43)
        elif title == "Nod":
            cam(116.97, 4.13, 4.15 - 0.43 * u, 1.27, 0.22, y=-0.74)
        else:
            cam(123.18, 4.41, 4.16, -1.47, 0.05)
    elif t < 30:
        show = ramp(24.8, 25.39) * (1 - ramp(27.1, 28))
        pose(
            "Eli",
            217.42,
            1.82,
            0.31,
            head=(0.08, 0.14, -0.27 + 0.85 * show),
            arms=(-0.12, -0.19 - 0.26 * show),
            wide=(0.16, 0.13 + 1.52 * show),
            brow=0.65,
            shock=0.32,
            weight=0.06 * sin(t * 4),
            gaze=(show, -0.43),
        )
        for j, (name, x) in enumerate([("Kit", 213.1), ("Finn", 226.65)]):
            laugh = ramp(26.63 + j * 0.45, 27.67 + j * 0.3)
            q = sin((t + j) * (11 + j * 1.6)) * laugh
            pose(
                name,
                x,
                -0.32,
                (1 - j * 2) * 0.79,
                head=(-0.21 * abs(q), 0.13 * q, -0.26 * (1 - j * 2)),
                arms=(-0.5 - 0.46 * q, -0.8 + 0.41 * q),
                tilt=0.19 * q,
                wink=abs(q),
                brow=0.66,
            )
        if title == "Presentation":
            cam(219.65, 4.21, 12.54 - u * 0.72, 1.47, 0.39, -1.26, y=1.77)
        elif title == "Laughter":
            cam(226.08, 4, 5.93, -1.75, 0.32)
        else:
            cam(217.4, 4.55, 3.81, 0.26, 0.15, y=1.89)
    elif t < 35.9:
        lift = ramp(31.52, 32.36)
        scare = ramp(32.3, 33)
        pose(
            "Eli",
            -0.51,
            -2.14,
            -0.2,
            head=(0.23 * lift, 0.09 * wave * 0.24, -0.31 * lift),
            arms=(-0.22 - 1.3 * lift, -0.21),
            wide=(-0.29 * lift, 0.15),
            brow=0.9 * scare,
            shock=scare,
            gaze=(-0.7 * lift, -0.74 * lift),
        )
        phone = hand("Eli", "R") + Vector((0, -0.47, 0.41))
        stage("Phone", phone, (-0.03, 0.026 * wave, -0.07), 0.74)
        if title == "Buzz":
            cam(-0.61, 3.41, 9 - 3 * u, 0.15, 0.37, y=-2.2)
        else:
            cam(phone.x, phone.z, 2.42 - 0.23 * u, -0.07, 0.05, y=phone.y)
    elif t < 44:
        if t < 41.55:
            pose(
                "Eli",
                -8,
                -4.9,
                pi / 2,
                head=(-0.23, 0.04 * wave, -0.39),
                shock=1,
                brow=0.94,
                gaze=(0.78, 0.11),
                walk=(35.9, 4.62, 26, 1.6),
            )
            xx = A["Eli"]["root"].location.x
            if title == "Sprint":
                cam(xx + 1, 3.22, 10.03 - 1.5 * u, 3.4, -1.46, -2.2, y=-4.9)
            else:
                cam(xx + 0.62, 4.1, 4.62, 2.7, 0.33, -0.74, y=-4.9)
            pose(
                "Bea",
                1,
                1,
                0.44,
                walk=(35.9, 1.45, 9, 0.76),
                head=(0.1, 0.07, -0.32),
                shock=0.55,
            )
            pose(
                "Finn",
                21.54,
                1.86,
                -pi / 2,
                walk=(36.37, 1.98, 12, 0.69),
                arms=(-0.38, -0.16),
            )
        else:
            pose(
                "Eli",
                32,
                -4.9,
                pi,
                walk=(41.55, 4.31, 10, 0.91),
                head=(-0.26, 0, 0.15),
                shock=0.92,
            )
            cam(32, 3.58, 15.2 - 5 * u, -1, 1.6, -1.8, y=0.45 + 3.1 * u)
            pose("Kit", 27, 2, -0.42, head=(0.1, -0.2, 0.48), brow=0.64)
    else:
        ward(A, pose, stage, cam, hand, point, ramp, beat, title, t, u, wave)
    for name, p in P.items():
        if name not in placed and (f == 451 or p.location.z > -90):
            key(p, "location", f, (0, 0, -100))
    q = (aim - eye).to_track_quat("-Z", "Y")
    key(CAM, "location", f, eye)
    key(CAM, "rotation_euler", f, q.to_euler())

    def project(p):
        x, y, z = q.inverted() @ (p - eye)
        return (-1, -1) if z >= -0.1 else (0.5 - x / (z * W), 0.5 - y / (z * H))

    return active, project


def ward(A, pose, stage, cam, hand, point, ramp, beat, title, t, u, wave):
    # A shared warm colour on the two transfer pulses links the newborn cut to the present.
    if 68 <= t < 84.2:
        if t < 75:
            press = beat(72.75, 0.64)
            nod = beat(72.4, 0.75)
            pose(
                "Mother",
                420.45,
                0.42,
                -0.19,
                head=(0.31 + 0.16 * nod, -0.14, -0.27),
                arms=(-1.42, -1.34 - 0.18 * press),
                wide=(-0.06, -0.31),
                shock=0.58,
                brow=0.71,
                gaze=(-0.67, -0.97),
                tilt=0.03 * sin(5 * t),
            )
            pose(
                "Eli",
                419.5,
                -1.31,
                0.05,
                head=(-0.08, 0.14, 0.24),
                arms=(-0.42, -0.31),
                scale=0.298,
                z=2.69 + 0.062 * sin(t * 4),
                wink=1,
            )
            stage("Console", (422.53, -1.6, 0.18), size=0.79)
            stage("Birth", (422.53, -2.324, 2.78), (pi / 2, 0, 0), size=0.79)
            cam(
                421.21,
                3.85,
                10.52 - u if t < 71 else 10.74 - 0.38 * u,
                0.15,
                0.46,
                -0.75,
                y=-0.51,
            )
        elif t < 78.1:
            pose(
                "Eli",
                417.96,
                -0.24,
                0.91,
                head=(-0.25, 0.04, 0.14),
                arms=(-0.6, -1.14),
                scale=0.64,
                shock=0.49,
            )
            pose(
                "Mother",
                421.67,
                0.24,
                -0.55,
                head=(0.21, 0.08, -0.16),
                arms=(-1.31, -0.58),
                wide=(-0.21, 0.24),
                gaze=(-0.66, -0.42),
            )
            stage(
                "Note",
                hand("Mother", "R") + Vector((0.45, -0.66, -0.08)),
                (0, 0.04 * sin(t * 4), -0.14),
            )
            cam(420.35, 3.65, 9.3 - 2.44 * u, 0.03, 0.35, y=-0.55)
        elif t < 81.25:
            kick = beat(79.23, 0.43)
            travel = ramp(79.17, 80.43)
            pose(
                "Eli",
                517.85,
                -1.49,
                1.05,
                head=(0.21, -0.06, 0.08),
                arms=(-0.84, -0.7),
                scale=0.69,
                tilt=0.16 - 0.21 * kick,
                walk=(78.1, 3.41, 5, 0.88),
            )
            pose(
                "Mother",
                522.4,
                1.45,
                -0.17,
                head=(-0.15, 0.095 * wave, -0.14),
                arms=(-0.23, -0.33),
                wide=(2.51 + 0.28 * wave, 2.43 - 0.38 * wave),
                shock=0.87,
                brow=0.85,
                weight=0.145 * wave,
            )
            stage(
                "Football",
                (
                    520.01 + 6.6 * travel,
                    -1.99 + 6.48 * travel,
                    0.61 + 2.6 * sin(pi * travel),
                ),
                (0.2, t * 12, 0),
            )
            cam(520.54 + u * 0.44, 3.26 + u * 0.46, 12.17 - u * 1.95, -0.84, 0.82, 1.48)
        else:
            squeeze = ramp(81.25, 82.33)
            pose(
                "Eli",
                418.4,
                -0.44,
                0.95,
                scale=0.65,
                head=(-0.26, 0.21, 0),
                arms=(-1.28, -1.51),
                wink=ramp(82, 82.42),
                travel=(81.25, 1.08, 3, 0.84, 0),
            )
            pose(
                "Mother",
                421.52,
                0.05,
                -1.06,
                head=(0.32, 0.08, 0.2),
                arms=(-0.62 - 0.37 * squeeze, -0.82 - 0.35 * squeeze),
                wide=(0.32, 0.14),
                tilt=0.21 * squeeze,
                wink=ramp(82, 82.53),
                travel=(81.25, 1.08, 3, -0.82, 0),
            )
            cam(420, 3.23, 7.63 - 0.43 * u, 0.64, 0.31, -1.26)
    else:
        hug = ramp(96.57, 98.12) * (1 - ramp(99.13, 100.63))
        cry = ramp(94.78, 96.8) * (1 - ramp(101.65, 104))
        no = sin(14 * t) * ramp(87.46, 88.49) * (1 - ramp(89.63, 90.13))
        enter = ramp(105, 106.27)
        nod = beat(100.38, 0.7)
        panic = beat(112.89, 0.59) + 0.6 * beat(113.72, 0.38)
        if t < 105:
            pose(
                "Mother",
                322.53 if t < 99.13 else 321.11,
                -0.53 if t < 99.13 else -1,
                -0.72,
                twist=-0.43 * hug,
                travel=(96.57, 1.55, 4, -1.42, -0.47)
                if 96.57 <= t < 99.13
                else (99.13, 1.5, 4, 1.42, 0.47)
                if t >= 99.13
                else None,
                head=(
                    0.155 + cry * 0.165 - 0.28 * nod,
                    0.11 - 0.21 * nod,
                    0.42 * no + 0.26 - 0.26 * hug,
                ),
                arms=(
                    -0.12 - 1.51 * hug - 0.83 * abs(no),
                    -0.18 - 1.37 * hug - 0.72 * nod,
                ),
                wide=(0.18 + 0.26 * abs(no), 0.16 + 0.38 * abs(no)),
                brow=0.68 + 0.29 * cry,
                shock=0.24 + 0.57 * abs(no) + 0.44 * nod,
                gaze=(-0.63, 0.18 * nod),
                tilt=0.1 * hug,
                wink=0.94 * hug,
            )
            if cry > 0:
                for j in (-1, 1):
                    q = (t * 1.15 + 0.13 * j) % 1
                    stage(
                        str(j),
                        point("Mother", "Head", (0.225 * j, -0.706, 0.56 - 0.52 * q)),
                        size=cry * (1 - 0.37 * q),
                    )
        if t < 68 or t >= 84.2:
            reach = beat(90.45, 0.61) + beat(87.48, 0.5)
            smile = beat(103.2, 0.95)
            gazeup = beat(57.99, 0.85) + beat(91.65, 1.25) + beat(111.15, 0.66)
            travel = None
            ex, ey = -2.08, -0.63
            if 84.2 <= t < 91.4:
                ex = -5.35
                travel = (84.2, 2.77, 7, 3.24, -1.42)
            elif 91.4 <= t < 95.6:
                ex, ey = -2.11, -2.05
                travel = (91.4, 1.34, 4, 0, 1.42)
            elif 95.6 <= t < 105:
                ex = -2.11
                travel = (95.6, 1.3, 3, 1.12, 0)
            elif t >= 105:
                ex, ey = -0.99, -0.63
                travel = (105, 1.43, 5, 2.88, 0.22)
            face = 0.82 if t < 105 else 0.82 - enter * 1.62
            lookdown = reach * 0.43 + beat(55, 0.88) * 0.24
            pose(
                "Eli",
                320 + ex,
                ey,
                face,
                twist=-0.95 * reach + 0.21 * ramp(84.2, 84.6) * (1 - ramp(86.4, 87))
                if t < 105
                else 0,
                head=(
                    lookdown - 0.32 * gazeup - 0.19 * panic - 0.13 * smile,
                    -0.09 + 0.28 * smile + 0.16 * panic,
                    -0.15 + 0.44 * enter + 0.21 * hug,
                ),
                arms=(
                    -0.13 - 1.36 * hug - 0.38 * panic,
                    -0.13 - 1.04 * reach - 1.38 * hug - 0.65 * panic,
                ),
                wide=(0.086 + 0.96 * panic, 0.091 - 0.14 * reach + 0.98 * panic),
                shock=0.34 + 0.59 * panic + 0.39 * gazeup,
                gaze=(0.58 - enter, gazeup - 0.83 * reach),
                brow=0.57 - 0.92 * panic,
                tilt=0.19 * reach + 0.115 * hug + 0.17 * panic,
                wink=0.89 * hug + 0.9 * smile,
                travel=travel,
            )
        if 47.7 <= t < 68:
            explain = beat(52.11, 0.61) + beat(53.32, 0.54)
            see = ramp(60.17, 61.07)
            pose(
                "Doctor",
                319.88,
                1.66,
                -0.39,
                head=(
                    0.16 * explain + 0.33 * see,
                    0.09 + 0.13 * see,
                    -0.24 + 0.14 * explain,
                ),
                arms=(
                    -0.38 - 0.93 * explain - 1.09 * see,
                    -0.29 - 0.38 * explain - 1.1 * see,
                ),
                wide=(0.24, 0.18 + 0.21 * explain),
                brow=0.27 + 0.64 * see,
                gaze=(-0.38, -0.76 * see),
                shock=0.7 * see,
            )
            if t >= 61.24:
                lift = ramp(61.24, 62.76)
                stage(
                    "Chart",
                    (320, -1.88, 0.17 + 3.68 * lift),
                    (0.03, 0.21 * (1 - lift), 0.04 * (1 - lift)),
                )
        if t >= 105:
            offer = beat(109.8, 0.74)
            shrug = beat(107.3, 0.77) + beat(115.84, 1.25)
            pose(
                "Jay",
                313.66,
                -0.63,
                pi / 2 - 0.82 * ramp(106.16, 106.68),
                head=(-0.09 + 0.21 * offer, 0.18 * shrug, 0.2 - 0.26 * shrug),
                arms=(-0.21 - 0.94 * shrug, -0.18 - 1.14 * offer - 0.86 * shrug),
                wide=(0.13 + 1.01 * shrug, 0.08 + 0.88 * shrug),
                brow=0.52,
                gaze=(0.72, -0.75 * offer),
                shock=0.31 + 0.44 * shrug,
                travel=(105, 1.43, 7, 4.73, 0),
            )
        device = 54.1 <= t < 60 or 84.2 <= t < 95.6 or 108.4 <= t < 110.65
        if device:
            stage("Console", (320, -2.22, 0))
            label = (
                "Blank"
                if t < 87.43
                else "99"
                if t < 90.7
                else "Done"
                if t < 108.4
                else "Big"
            )
            stage(label, (320, -3.102, 3.26), (pi / 2, 0, 0))
        if title == "One":
            cam(322.52, 4.24, 6.32 - 1.83 * u, -1, 0.37, y=-0.5)
        elif title == "Diagnosis":
            cam(320, 3.93, 12.75 - 1.17 * u, -1.6, 0.88, 2.1)
        elif title == "Doctor":
            cam(319.88, 4.27, 4.71 - 0.54 * u, -0.15, 0.17, y=1.48)
        elif title == "Machine":
            cam(320, 3.47, 10 - 2 * u, 0.97, 1.41, -0.98, y=-1.38)
        elif title == "Cost":
            cam(317.93, 4.54, 4.47 - 0.6 * u, 0.42, -0.24, y=-0.68)
        elif title == "Recognition":
            cam(319.8, 4.13, 6.37, -0.83, 0.24, 0.63, y=1.03)
        elif title == "Record":
            cam(320, 3.82, 6.74 - 0.25 * u, 0.03, 0.04, y=-2.05)
        elif title == "Approach":
            cam(318.4, 3.27, 13 - 1.71 * u, -2.2, 0.97, 3.21)
        elif title == "Selection":
            cam(320, 3.28, 5.28 - 0.28 * u, 0.47, 0.42, y=-3.05)
        elif title == "Refusal":
            cam(322.46, 4.29, 4.99, -0.92, 0.17, y=-0.51)
        elif title == "Confirm":
            cam(319.31, 3.21, 6.77, -1.65, 0.62, y=-2.67)
        elif title == "Exchange":
            cam(320, 3.61, 12.7 - 1.3 * u, 0.08, 0.76, 1.1)
        elif title == "Tears":
            cam(322.38, 4.53, 3.87, -0.57, 0.14, y=-0.64)
        elif title == "Embrace":
            cam(320, 3.49, 9.25 - u, 1.62, 0.49, -2.1, y=-0.68)
        elif title == "Why":
            cam(321.22 + 1.31 * ramp(99.13, 100.63), 4.34, 4.81, -1.31, 0.32, y=-0.62)
        elif title == "Resolve":
            cam(319, 4.4, 4.75 - 0.36 * u, 1.52, 0.04, y=-0.6)
        elif title == "Arrival":
            cam(317.7 + 1.9 * u, 3.35, 13.43 - 1.47 * u, 0.77, 0.62)
        elif title == "Friend":
            cam(A["Jay"]["root"].location.x, 4.31, 5.13 - 0.5 * u, 1.13, 0.14, y=-0.62)
        elif title == "Million":
            cam(320, 3.62, 10.96 - 1.1 * u, 0.55, 0.98, y=-0.87)
        elif title == "Receipt":
            cam(320, 4.17, 10.76 - 0.74 * u, 0.37, 0.11)
        elif title == "Seriously":
            cam(321.9, 4.35, 5.36 - 1.37 * ramp(112.41, 112.76), -0.88, 0.13, y=-0.48)
        elif title == "Friends":
            cam(320, 3.73, 11.51, 1.67, 0.53, -2.92)
        else:
            cam(321.89, 4.53, 5.69 - 2.23 * ramp(118.46, 119.13), -0.45, 0.11, y=-0.45)
    for k, src, dst, amt in TRANSFERS:
        life = t - (k - 1) / 30
        if -0.26 <= life < 1.6:
            for j in range(13):
                q = (life + 0.26 - j * 0.055) / 1.07
                if 0 <= q <= 1:
                    a = point(src, "Head", (0, -0.8, 0.51))
                    b = point(dst, "Head", (0, -0.8, 0.51))
                    stage(
                        "spark" + str(j),
                        a.lerp(b, q)
                        + Vector(
                            (
                                0,
                                -0.78 * sin(pi * q),
                                1.25 * sin(pi * q) + 0.15 * sin(11 * q + j),
                            )
                        ),
                        size=sin(pi * q) * 1.27,
                    )
