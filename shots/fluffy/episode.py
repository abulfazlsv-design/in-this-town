"""Frame-accurate performances on the same set as the five Fluffy poses."""

from math import sin, cos, pi, tau
import json
import bpy
from mathutils import Vector
import action, eli, overlay, camera
from action import key
from motion import ease
from performance import pose_for_frame
from world import orb

# First frame, name, centre of interest, starting camera, end camera, lens, aperture.
HERO = (-4.84, 0.6, 3.18)
GROUP = (-5.03, 1.15, 3.77)
STREET = (-2.27, 3.91, 6.75)
POCKET = (-1.56, -3.78, 3.68)
OPEN = (-4.755, -2.52, 3.99)
WIDE = (6.45, -26.44, 8.95)
CUTS = [
    (1, "Double take", HERO, OPEN, (-4.84, -2.27, 3.77), 33, 0.63),
    (11, "Accusation", GROUP, (-4.67, -8.13, 3.71), (-5.4, -7.76, 3.84), 23, 1.7),
    (
        46,
        "Eli hears",
        (-2.39, 1.93, 4.52),
        (-3.23, -3.24, 4.45),
        (-3.3, -2.78, 4.65),
        34,
        1.8,
    ),
    (61, "Mommy say", HERO, (-5.49, -3.32, 3.59), (-5.03, -2.94, 3.88), 32, 0.9),
    (107, "Me no fat", HERO, (-4.17, -2.99, 3.6), (-4.56, -2.84, 3.9), 32, 0.8),
    (145, "Me fluffy", HERO, (-4.72, -2.97, 4.08), OPEN, 33, 0.52),
    (172, "The cheeks settle", HERO, OPEN, (-4.59, -3.3, 4.1), 33, 0.75),
    (
        194,
        "Mother blinks",
        (-7.82, 1.24, 4.47),
        (-6.43, -4.41, 4.22),
        (-6.94, -3.24, 4.53),
        33,
        1.6,
    ),
    (218, "Two looks", GROUP, (-5.3, -7.95, 4.4), (-4.57, -8.36, 3.44), 23, 2),
    (247, "Little groove", HERO, (-5.31, -3.7, 3.14), (-4.61, -2.83, 3.79), 31, 1),
    (271, "In this town", STREET, (3.82, -19.7, 6.98), WIDE, 21, 6),
    (332, "Even my hamster", HERO, (-4.88, -4, 4.05), OPEN, 33, 0.9),
    (
        361,
        "Wagwan",
        (3.5, -3.64, 4.18),
        (2.28, -10.04, 4.5),
        (1.72, -9.61, 4.16),
        31,
        1.5,
    ),
    (
        380,
        "Good morning",
        (-1.39, -3.59, 4.26),
        (-0.11, -9.83, 4.38),
        (-0.49, -8.93, 4.66),
        32,
        1.6,
    ),
    (
        412,
        "Music stops",
        (0.88, -3.51, 3.7),
        (0.86, -17.35, 5.2),
        (1.38, -17.72, 5.23),
        23,
        3,
    ),
    (
        460,
        "Still staring",
        (3.48, -3.53, 4.45),
        (2.11, -9.07, 4.05),
        (2.11, -8.14, 4.56),
        32,
        1.5,
    ),
    (
        495,
        "Missed the cue",
        (-1.43, -3.62, 4.21),
        (-3.1, -11.99, 4.9),
        (-0.12, -10.1, 4.22),
        33,
        2,
    ),
    (
        557,
        "Forced grin",
        (-1.42, -3.52, 4.52),
        (-0.09, -9.32, 4.63),
        (-0.53, -8.11, 4.27),
        32,
        1.5,
    ),
    (
        616,
        "Copy the wave",
        (0.97, -3.53, 3.53),
        (-0.52, -17.55, 5.09),
        (2.19, -17.44, 4.14),
        23,
        3,
    ),
    (
        673,
        "The way they talked",
        (3.5, -3.62, 4.38),
        (1.94, -9.73, 3.74),
        (2.19, -9.02, 4.22),
        33,
        1.9,
    ),
    (
        707,
        "Mirror dance",
        (0.86, -3.5, 3.44),
        (2.23, -18.54, 4.45),
        (-0.41, -18.35, 3.08),
        23,
        4,
    ),
    (
        754,
        "Copy the steps",
        (0.88, -4.38, 1.81),
        (0.33, -17.79, 1.2),
        (1.48, -20.4, 1.53),
        24,
        3,
    ),
    (818, "Already fits", HERO, (-4.25, -3.25, 4.1), OPEN, 33, 0.8),
    (
        865,
        "Patty one",
        (3.18, -1.2, 3.78),
        (2.93, -8.48, 4.08),
        (3.04, -8.18, 4.31),
        26,
        1.7,
    ),
    (
        886,
        "Patty two",
        (2.43, -1.61, 4.05),
        (1.35, -8.52, 4.62),
        (1.7, -8.27, 4.11),
        29,
        1.6,
    ),
    (
        905,
        "Patty three",
        (2.44, -1.73, 4.14),
        (3.27, -8.31, 3.83),
        (2.74, -7.71, 4.02),
        31,
        1.6,
    ),
    (
        935,
        "Footsteps",
        (1.18, -0.78, 3.48),
        (1.4, -14.53, 5.1),
        (0.26, -13.93, 4.04),
        23,
        3,
    ),
    (985, "Caught", (2.61, -1.49, 4.4), (1.96, -7.59, 4.8), (2.17, -6.34, 4.2), 33, 2),
    (
        1014,
        "ELI",
        (-7.84, 1.36, 4.48),
        (-6.11, -4.37, 4.04),
        (-6.58, -3.43, 4.35),
        33,
        1.6,
    ),
    (1037, "Not me", GROUP, (-4.55, -8.61, 4.47), (-5.11, -8.17, 3.74), 23, 2),
    (
        1085,
        "Blame",
        (-3.69, 0.99, 3.82),
        (-4.51, -7.28, 4.27),
        (-4.03, -6.53, 3.77),
        25,
        2,
    ),
    (1122, "Innocent", HERO, (-4.71, -3.33, 3.78), OPEN, 33, 0.78),
    (1154, "All eyes", GROUP, (-5.08, -8.42, 3.25), (-5.08, -8.56, 3.43), 23, 2),
    (
        1165,
        "His own beat",
        POCKET,
        (-2.61, -14.18, 3.28),
        (-0.34, -13.33, 4.2),
        28,
        2.1,
    ),
    (
        1223,
        "Pocket bounce",
        (-1.5, -4.57, 2.96),
        (-1.21, -8.17, 3.15),
        (-1.67, -7.55, 3.11),
        32,
        1.1,
    ),
    (
        1257,
        "Join in",
        (-1.03, -2.54, 3.66),
        (1.11, -22.49, 5.7),
        (-3.02, -23.53, 6.67),
        21,
        3.5,
    ),
    (
        1321,
        "Your own way",
        POCKET,
        (-2.72, -11.67, 4.13),
        (-0.65, -10.67, 3.36),
        35,
        1.38,
    ),
    (1415, "Together", POCKET, (-0.65, -10.67, 3.36), (-1.14, -9.56, 3.37), 35, 1.38),
    (1477, "Back to the crate", HERO, (-4.46, -3.03, 4.16), OPEN, 33, 0.63),
]
END = 1500


def lens(s, f):
    i = max(i for i, c in enumerate(CUTS) if f >= c[0])
    start, name, aim, first, last, mm, stop = CUTS[i]
    end = CUTS[i + 1][0] - 1 if i + 1 < len(CUTS) else END
    u = ease((f - start) / max(1, end - start))
    if start == 1122:
        u = ease((f - start) / 7)
    cam = s.camera
    eye = Vector(first).lerp(Vector(last), u)
    aim = Vector(aim)
    if start == 271:
        aim = Vector((-1.03, 0, 4.93)).lerp(aim, u)
    if start == 754:
        aim.y -= 1.48 * u
    if start in (1321, 1415):
        aim.z += 0.39
    if start == 412:
        eye.z += 0.087 * sin((f - 412) * 1.6) * max(0, 1 - (f - 412) / 7)
    q = (aim - eye).to_track_quat("-Z", "Y")
    key(cam, "location", f, eye)
    key(cam, "rotation_euler", f, q.to_euler())
    focus = (aim - eye).length - (
        0.33
        if name in ("Pocket bounce", "Double take") or tuple(CUTS[i][2]) == HERO
        else 0.59
    )
    key(cam.data, "lens", f, mm)
    for prop, value in [("focus_distance", focus), ("aperture_fstop", stop)]:
        setattr(cam.data.dof, prop, value)
        cam.data.keyframe_insert(data_path="dof." + prop, frame=f)
    return mm, focus


def steps(t, lead, eli=False):
    # Zero horizontal travel invokes V4's alternating planted-foot solver.
    for start, n in (
        (20.94 if eli else 20.625, 6),
        (39.0625 if eli else 40.625, 15 if eli else 13),
    ):
        at = start + lead
        if at <= t < at + n * 0.625:
            return (at, n * 0.625, n, 0, 0)
    if not eli and 9 <= t < 13.75:
        return (9 + lead, 4.375, 7, 0, 0)
    return None


def act(f, A, H, plan, pie, smile):
    # The cut from the pocket returns to exactly the opening animal pose.
    t = (f - 1) / 30
    if f == 1500:
        t = 0
    if 1128 <= f <= 1153:
        t = 1127 / 30

    def ramp(a, b):
        return ease((t - a) / (b - a))

    def pulse(at, width=0.22):
        return 1 - ease(abs(t - at) / width)

    def window(a, b, w=0.2):
        return ramp(a, a + w) - ramp(b - w, b)

    def rhythm(at):
        return tau * at / 0.625

    beat = rhythm(t)
    street = 271 <= f < 332 or 361 <= f < 818 or 1165 <= f < 1477
    pocket = 1165 <= f < 1477
    lunch = 865 <= f < 1014
    cast = pose_for_frame(A, f, plan, [])
    # A dancer leads, Eli copies her late, then finds his own syncopation.
    stop = window(13.59, 20.72, 0.18)
    dance = window(11.62, 13.93) + window(20.37, 25.39) + window(40.61, 49.34, 0.57)
    for j, (n, x, y, yaw) in enumerate(
        [
            ("Bea", 3.5, -3.54, -0.38),
            ("Jay", 8.55, -4.21, -0.76),
            ("Kai", -12.14, -6.64, 0.72),
            ("Rue", -6.78, -3.15, 0.42),
            ("Finn", -1.83, -10.07, 1.21),
        ]
    ):
        if not street or (n == "Finn" and f >= 332):
            x = 14.07 + j * 4.55 if j < 3 else -22.4 - j * 4.72
        at = t - j * 0.077
        w = rhythm(at)
        groove = max(dance, window(8.67, 11.38)) * (1 - stop)
        wave = (window(11.95, 12.85) + window(20.55, 22.58)) if not j else 0
        stride = (25.1, 1.69, 5, 0, -2.48) if not j and 754 <= f < 818 else None
        if n == "Finn" and street and f < 332:
            stride = (8.96, 2.32, 7, 3.52, 0)
        if n == "Rue" and 271 <= f < 332:
            stride = (8.94, 2.1, 6, -2.71, 0)
        if n == "Bea" and f >= 754 and f < 818:
            yaw = 0
        if not stride and street:
            stride = steps(t, j * 0.058)
        turn = stop * (0.38 if x > 0 else -0.38)
        cast(
            n,
            x,
            y,
            yaw,
            travel=stride,
            head=(
                -0.08 * groove * cos(w) + 0.09 * stop,
                0.18 * groove * sin(w) - 0.17 * stop,
                -turn - 0.19 * groove * cos(w * 0.5),
            ),
            arms=(
                -0.28 - 0.9 * groove * (1 + 0.65 * sin(w)) - 0.58 * stop,
                -0.24 - 0.77 * groove * (1 - 0.65 * sin(w)) - wave - 0.38 * stop,
            ),
            wide=(
                0.13 + groove * (0.4 + 0.22 * cos(w)),
                0.13 + groove * (0.42 + 0.26 * sin(w)) + 0.36 * wave,
            ),
            twist=0.23 * groove * cos(w * 0.5),
            weight=0.137 * groove * sin(w),
            tilt=0.071 * groove * cos(w * 2),
            brow=0.36 + 0.43 * wave - 0.84 * stop,
            shock=0.51 * stop + 0.27 * groove,
            gaze=(-0.85 if x > 0 else 0.8, -0.25 * stop),
        )
    cast(
        "Crowd",
        4.52,
        3.33,
        -0.1,
        arms=(-1.07 - 0.14 * sin(beat), -0.57 - 0.64 * window(28.8, 31.2)),
        wide=(0.13, 0.14),
        head=(0.08 + 0.07 * cos(beat), -0.11, -0.26),
        gaze=(-0.73, -0.32),
        brow=0.35,
    )
    # Mom enters the wide view from screen left. The following reverse angle is at the crate.
    point = window(0.01, 2.19, 0.25) + window(33.58, 35.81, 0.27)
    tap = pulse(0.19) + pulse(0.84) + pulse(1.59) + pulse(34.1)
    mx, my, myaw = (-5.1, -1.44, 0.63) if lunch else (-7.99, 1.39, 0.31)
    cast(
        "Mother",
        mx,
        my,
        myaw,
        travel=(31.1, 1.78, 6, 3.03, 0) if lunch else None,
        head=(
            0.12 + 0.071 * tap,
            -0.11 + 0.22 * pulse(6.88, 0.37),
            0.27 - 0.35 * pulse(7.43, 0.31),
        ),
        arms=(-0.13 - 0.36 * pulse(34.14), -0.11 - 1.645 * point - 0.056 * tap),
        turn=(0, 0.38),
        wide=(0.16, 0.11),
        gaze=(0.81, -0.71 + 0.63 * tap),
        brow=-0.87 + 1.6 * pulse(6.9, 0.45),
        tilt=0.045 + 0.052 * tap,
        shock=0.46 + 0.41 * tap,
        wink=pulse(6.64, 0.13),
    )
    joy = 0
    bite = sum(pulse(v, 0.285) for v in (29.26, 29.89, 30.52))
    if lunch:
        alarm = ramp(31.3, 32.95)
        cast(
            "Eli",
            2.62,
            -1.23,
            0.116,
            head=(
                0.18 - 0.14 * bite - 0.31 * alarm,
                0.15 - 0.34 * alarm,
                -0.41 - 0.33 * alarm,
            ),
            gaze=(-0.59, -0.84 + 0.94 * alarm),
            arms=(-1.19 - 0.28 * bite + 0.81 * alarm, -0.43 - 0.78 * alarm),
            wide=(0.17, 0.23 + 0.24 * alarm),
            turn=(0.31 + 0.25 * bite, 0.05),
            brow=0.53 + 0.42 * alarm,
            shock=0.32 + 0.66 * alarm,
            weight=-0.12 * alarm,
        )
    elif street:
        copy = window(20.82, 25.67, 0.24)
        fake = window(18.63, 25.71, 0.39)
        hello = window(12.54, 13.99, 0.23) + window(19.49, 20.54, 0.18)
        nod = pulse(12.99) + pulse(13.4) + pulse(19.77) + pulse(20.19)
        a = rhythm(t - 0.287)
        own = window(38.85, 49.41, 0.63)
        sway = 0.145 * own * sin(beat * 0.5) + 0.113 * copy * sin(a)
        stride = 754 <= f < 818
        cast(
            "Eli",
            -1.42,
            -3.54,
            0 if stride else 0.06,
            travel=(25.4, 1.7, 5, 0, -2.48) if stride else steps(t, 0, True),
            head=(
                0.034 + 0.18 * nod + 0.13 * own * cos(beat) + 0.14 * copy * sin(a),
                -0.13 * fake - 0.21 * own * cos(beat * 0.5),
                0.43 * (1 - own) + 0.14 * own * sin(beat),
            ),
            arms=(
                -0.19
                - 0.79 * copy * (1 + 0.65 * sin(a))
                - 0.55 * own * (1 + 0.57 * cos(beat)),
                -0.18 - 1.35 * hello - 0.91 * copy * (1 - 0.6 * sin(a)) - 0.57 * own,
            ),
            wide=(
                0.11 + 0.42 * copy + 0.83 * own * (1 + 0.69 * cos(beat * 0.5)),
                0.12
                + 0.35 * hello
                + 0.36 * copy
                + own * (0.83 - 0.52 * cos(beat * 0.5)),
            ),
            gaze=(
                0.79 - 0.69 * own,
                -0.84 * window(40.35, 41.8) - 0.63 * window(44.2, 45.68),
            ),
            tilt=0.06 * nod + 0.095 * own * sin(beat),
            twist=0.16 * copy * cos(a * 0.5) + 0.28 * own * sin(beat * 0.5),
            weight=sway,
            brow=0.67 - 0.93 * stop,
            shock=0.14 + 0.74 * stop + 0.14 * copy,
        )
        joy = 0.76 * fake + 0.93 * own
    else:
        deny = window(34.56, 37.57, 0.29)
        shock = pulse(1.71, 0.45) + pulse(7.6, 0.38) + pulse(34.96, 0.29)
        cast(
            "Eli",
            -2.27,
            2.14,
            -0.43,
            head=(
                0.23 - 0.2 * shock,
                -0.17 + 0.24 * shock,
                -0.18 + 0.31 * deny * sin(t * 16),
            ),
            tilt=0.078 - 0.115 * shock,
            gaze=(-0.85, -0.83 + 0.73 * shock),
            arms=(-0.13 - 1.31 * deny, -0.31 - 0.38 * shock),
            wide=(0.093, 0.33 + 0.17 * deny),
            turn=(-0.47 * deny, 0),
            brow=0.73,
            shock=0.56 + 0.44 * shock,
        )
    # Rest the existing smile controller whenever a voice takes over.
    if any(r["role"] == "Eli" and r["start"] <= t < r["end"] for r in plan["slots"]):
        joy = 0
    smile.value = joy
    smile.keyframe_insert(data_path="value", frame=f)
    eli_actor = A["Eli"]
    torso = eli_actor["root"].matrix_basis @ eli_actor["Torso"].matrix_basis
    hand = torso @ eli_actor["Shoulder.R"].matrix_basis @ Vector((0, -0.34, -1.82))
    key(pie, "location", f, hand + Vector((0.12, 0, 0.18)))
    key(pie, "rotation_euler", f, (0.61 + 0.11 * bite, -0.23, 0.29))
    key(pie, "scale", f, (1 - 0.24 * bite, 1 - 0.16 * bite, 1 - 0.14 * bite))
    animal(H, torso, t, f, pocket, plan["hamster"])


def animal(H, torso, t, f, pocket, cues):
    def pop(at, w=0.16):
        return 1 - ease(abs(t - at) / w)

    u = t - 2
    # Rhubarb drives nose and muzzle. No human jaw or speech during narration.
    value = next((c["value"] for c in cues if c["start"] <= u < c["end"]), "X")
    lift = {"B": 0.36, "C": 0.76, "D": 1, "E": 0.7, "G": 0.23, "H": 0.51}.get(value, 0)
    puff = pop(5.35, 0.59) + pop(37.56, 0.54)
    groove = pop(8.7, 1.2) + pop(11.5, 0.87) + pop(27.66, 1.13)
    w = t * tau / 0.625
    nod = pop(2.21) + pop(2.94) + pop(4.14) + pop(5.27) + pop(5.83)
    side = sin((u - 1.58) * 10) * pop(3.96, 0.65)
    root = H["root"]
    if pocket:
        key(
            root,
            "location",
            f,
            torso @ Vector((0, -0.72, 0.474 + 0.056 * (1 + sin(w - 0.56)))),
        )
        key(root, "rotation_euler", f, torso.to_euler())
        key(root, "scale", f, (0.607,) * 3)
    else:
        key(root, "location", f, (-4.84, 1.06, 2.326))
        key(root, "rotation_euler", f, (0, 0, 0.041 - 0.44 * pop(1.07, 0.89)))
        key(root, "scale", f, (1, 1, 1))
    key(
        H["head"],
        "location",
        f,
        (
            0.035 * side,
            -0.25,
            0.875 + 0.022 * sin(t * 6) + 0.041 * nod + 0.03 * groove * sin(w),
        ),
    )
    key(
        H["head"],
        "rotation_euler",
        f,
        (
            -0.214 + 0.103 * nod - 0.046 * puff,
            -0.11 + 0.16 * groove * sin(w) + 0.26 * pop(37.48, 0.46) + 0.091 * side,
            0.025 + 0.31 * side - 0.29 * pop(1.23, 0.72) + 0.15 * groove * cos(w),
        ),
    )
    for muzzle in H["muzzles"]:
        key(muzzle, "scale", f, (1 + 0.045 * lift, 1 + 0.07 * lift, 1 - 0.085 * lift))
    key(
        H["nose"],
        "location",
        f,
        (0, -0.627 - 0.016 * lift, -0.066 + 0.023 * lift + 0.005 * sin(35 * t)),
    )
    blink = max(
        pop(at, 0.096)
        for at in (
            1.81,
            3.47,
            5.96,
            8.27,
            11.63,
            27.54,
            37.14,
            39.85,
            41.51,
            45.8,
            48.73,
        )
    )
    for j, sign in enumerate((-1, 1)):
        key(H["eyes"][j], "scale", f, (1, 1, 1 - 0.94 * blink))
        key(
            H["ears"][j],
            "rotation_euler",
            f,
            (
                0.15 + 0.094 * sin(w + j),
                sign * (0.32 + 0.19 * nod + 0.068 * sin(t * 17 + j)),
                sign * 0.22,
            ),
        )
        key(
            H["cheeks"][j],
            "scale",
            f,
            (1 + 0.105 * puff + 0.018 * lift, 1, 1 + 0.08 * puff - 0.02 * lift),
        )
        key(
            H["paws"][j],
            "location",
            f,
            (sign * 0.245, -0.628, 0.102 + 0.065 * pop(5.88 + 0.12 * j)),
        )


def captions(plan, optics):
    # The same projection as the still, corrected for animated lens and focus distance.
    spans = overlay.prepare(plan)
    words = ["Mommy", "say", "me", "fat.", "Me", "no", "fat.", "Me", "fluffy."]
    starts = [61, 71, 78, 82, 108, 116, 124, 145, 150, 170]
    for lo, hi in [(0, 2), (2, 4), (4, 7), (7, 9)]:
        for i in range(lo, hi):
            for f in range(starts[i], starts[i + 1]):
                spans[f] = (words[lo:hi], i - lo)
    panels = {}

    def panel(f, text, highlight, y, limit=0.84):
        ob = overlay.title(text, "ffffff", highlight)
        panels.setdefault(f, []).append((ob, y, limit))

    for f, (words, i) in spans.items():
        left = sum(len(x) + 1 for x in words[:i])
        panel(
            f,
            " ".join(words).upper(),
            (left, left + len(words[i])),
            0.736 if f >= 1321 else 0.915 if 1122 <= f < 1165 else 0.798,
        )
    for f in range(1122, 1165):
        panel(f, "ME NO FAT", (6, 9), 0.849, 0.59)
        panel(f, "ME FLUFFY", (3, 9), 0.78, 0.57)
    # A tiny camera-space skull on the silent replay. Poppins has no emoji glyph.
    label = panels[1122][-1][0]

    def dot(x, y, z, w, h, ink):
        part = orb(x, y, z, w, h, 0.018, "ffffff", label, "Caption skull")
        part.material_slots[0].link = "OBJECT"
        part.material_slots[0].material = camera.INK[ink]
        part.visible_shadow = part.visible_glossy = part.visible_diffuse = False
        part.visible_transmission = part.visible_volume_scatter = False

    for z, pad, ink in [(-0.04, 0.13, "100f19"), (0, 0, "ffffff")]:
        dot(3, 0.09, z, 0.71 + pad, 0.66 + pad, ink)
        dot(3, -0.17, z, 0.41 + pad, 0.34 + pad, ink)
    for x in (2.86, 3.14):
        dot(x, 0.06, 0.04, 0.196, 0.221, "100f19")
    dot(3, -0.103, 0.04, 0.088, 0.098, "100f19")
    for f in range(1321, 1501):
        panel(f, "FAKE IT LIKE ELI,", (13, 16), 0.902, 0.793)
        panel(f, "OR DANCE LIKE YOURSELF?", (14, 22), 0.836, 0.904)
    bpy.context.view_layer.update()
    widths = {
        a: max(
            max(v[0] for v in o.bound_box) - min(v[0] for v in o.bound_box)
            for o in a.children
        )
        for a in camera.labels.values()
    }
    last = set()
    for f, (mm, focus) in enumerate(optics, 1):
        active = set()
        for a, y, limit in panels.get(f, []):
            z = focus * 0.79
            height = 36 * z / mm
            scale = min(0.115, limit / widths[a]) * height * 9 / 16
            if a not in last and f > 1 and not (a, "location") in action.channels:
                key(a, "location", 1, (0, 0, 2))
            key(a, "location", f, (0, height * (y - 0.5), -z))
            key(a, "scale", f, (scale,) * 3)
            active.add(a)
        for a in last - active:
            key(a, "location", f, (0, 0, 2))
        last = active


def bake(s, out, A, H, pie, bag, smile):
    if (out / "Silent.blend").exists():
        raise ValueError("Choose an unused take")
    plan = json.loads((out / "audio.json").read_text())
    s.frame_end = END
    s["shot"] = "fluffy"
    s["stage"] = (
        "Animation with private working mix"
        if any(not r["recorded"] for r in plan["slots"])
        else "Master"
    )
    s.render.filepath = "//frames/#####"
    s.sync_mode = "AUDIO_SYNC"
    for start, name, *_ in CUTS:
        s.timeline_markers.new(name, frame=start)
    for row in plan["slots"]:
        s.timeline_markers.new(row["file"], frame=round(row["start"] * 30) + 1)
    for parts, windows in [
        (bag, [(1165, 1477)]),
        ((pie, *pie.children), [(865, 884), (886, 903), (905, 924)]),
    ]:
        for part in parts:
            for prop in ["hide_render", "hide_viewport"]:
                key(part, prop, 1, True)
                for start, stop in windows:
                    key(part, prop, start, False)
                    key(part, prop, stop, True)
    H["muzzles"] = [o for o in H["head"].children if o.name.startswith("Muzzle")]
    assert len(H["muzzles"]) == 2
    optics = []
    for f in range(1, END + 1):
        act(f, A, H, plan, pie, smile)
        optics.append(lens(s, f))
        if f % 300 == 0:
            print("Posed", f, flush=True)
    captions(plan, optics)
    for (obj, prop), track in action.channels.items():
        if (
            len(track) == END
            and getattr(obj, "type", None) in ("EMPTY", "MESH", "CURVES", "CAMERA")
            and not obj.name.startswith("Title ")
            and not obj.name.endswith(".Mouth")
        ):
            track[-1] = (END, track[0][1])
    action.flush()
    for owner in (s.camera.data, smile.id_data):
        for fc in owner.animation_data.action.fcurves:
            for p in fc.keyframe_points:
                p.interpolation = "LINEAR"
    s.frame_set(1)
    s["v4_objects"] = len(s.objects)
    s["pending_voices"] = sum(not row["recorded"] for row in plan["slots"])
    s["music_ready"] = True
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
    if bpy.data.sounds or bpy.data.libraries:
        raise ValueError("Unexpected linked audio")
    eli.require_eli(s)
    scene = out / "Silent.blend"
    mix = out / "dialogue.wav"
    bpy.ops.wm.save_as_mainfile(filepath=str(scene), compress=True, copy=True)
    meta = dict(
        visual_standard=eli.STYLE,
        shot="fluffy",
        frames=END,
        fps=30,
        rig_sha256=eli.RIG_SHA,
        scene_sha256=eli.sha(scene),
        pending_voices=s["pending_voices"],
        music=True,
        mix_sha256=eli.sha(mix),
        cuts=len(CUTS),
    )
    (out / "timing.json").write_text(json.dumps(meta, indent=2) + "\n")
    s.sequence_editor_create().sequences.new_sound("Fluffy", str(mix), 1, 1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Episode.blend"), compress=True)
