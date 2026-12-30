"""Bake the silent greeting on a new copy of the signed Eli V4 rig. No rendering."""

import sys
from math import atan2, cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "dialogue"))
import itertools

import eli

sc = bpy.context.scene
if (
    Path(bpy.data.filepath).resolve() != eli.rig_source()
    or bpy.app.version != (4, 3, 2)
    or bpy.data.actions
):
    raise RuntimeError("Start with the unmodified V4 rig in Blender 4.3.2")
eli.require_eli(sc)
target = Path(sys.argv[-1]).resolve()
if target.exists() or target.suffix != ".blend":
    raise ValueError("Choose a new .blend output")
obj = sc.objects
# The second pedestrian shares every mesh, curve and shader with Crowd.
source = obj["Crowd"]
copies = {o: o.copy() for o in [source, *source.children_recursive]}
for o, c in copies.items():
    c.name = eli.passer_name(o.name)
    c.parent = copies.get(o.parent)
    c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    sc.collection.objects.link(c)
sc["shot"] = "hello-v1"
sc.frame_start = 1
sc.frame_end = 150
sc.render.fps = 30
sc.render.fps_base = 1
sc.render.use_persistent_data = True
sc.render.use_sequencer = False
sc.render.filepath = "//frames/#####"
sc.cycles.device = "GPU"
for frame, label in [
    (1, "In stride"),
    (40, "A familiar face"),
    (63, "Double take"),
    (89, "Wave back"),
    (122, "Nod"),
    (135, "Off we go"),
]:
    sc.timeline_markers.new(label, frame=frame)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def curve(f, *keys):
    for (a, x), (b, y) in itertools.pairwise(keys):
        if f <= b:
            return x + (y - x) * ease((f - a) / (b - a))
    return keys[-1][1]


def key(o, path, x):
    setattr(o, path, x)
    o.keyframe_insert(path, frame=f)


def gait(t, n, length):
    # Half a stride to accelerate and brake. One foot stays locked through each swing.
    t = max(0, min(n, t))
    i = min(n - 1, int(t))
    u = t - i
    d = t - 0.5
    if t < 1:
        d = 0.5 * t * t
    if t > n - 1:
        d = n - 1 - 0.5 * (n - t) ** 2
    p = ease((u - 0.065) / 0.86)
    swing = max(0, i - 1) + (min(i + 1, n - 1) - max(0, i - 1)) * p
    feet = [(length * swing, sin(pi * p), p), (length * i, 0, 0)]
    if i % 2:
        feet.reverse()
    strength = min(1, t, n - t)
    return length * d, feet, strength


def pose(name, origin, yaw, t, n, stride, blinks):
    main = name == "Eli"
    friend = name == "Crowd"
    root = obj[name]

    def parts(label):
        return obj[name + "." + label]

    d, feet, moving = gait(t, n, stride)
    cycle = pi * t
    scale = root.scale.x
    orient = Matrix.Rotation(yaw, 3, "Z")
    nod = (
        curve(f, (100, 0), (110, -0.065), (117, 0.18), (125, -0.04), (132, 0))
        if main
        else 0
    )
    turn = (
        curve(
            f,
            (29, 0),
            (42, -0.22),
            (57, -0.89),
            (67, -0.72),
            (101, -0.9),
            (119, -0.42),
            (131, 0.06),
            (149, 0.19),
        )
        if main
        else 0
    )
    wave = (
        curve(
            f,
            (72, 0),
            (78, -0.09),
            (91, 2.4),
            (100, 1.93),
            (108, 2.45),
            (115, 2.15),
            (129, 0.06),
            (135, 0),
        )
        if main
        else 0
    )
    greet = (
        curve(
            f,
            (22, 0),
            (38, 2.54),
            (45, 2.12),
            (53, 2.61),
            (62, 2.14),
            (70, 2.45),
            (84, 0),
        )
        if friend
        else 0
    )
    breathing = 0.012 * sin(2 * pi * f / 73)
    dip = (
        curve(
            f,
            (46, 0),
            (58, -0.06),
            (67, 0.045),
            (76, -0.04),
            (90, 0.035),
            (111, 0),
            (119, -0.048),
            (131, 0),
        )
        if main
        else 0
    )
    sway = 0.066 * sin(cycle) * moving + (
        0.07 * sin(f * 0.091) * (1 - moving) if main else 0
    )
    rise = 0.096 + (0.051 * sin(cycle) ** 2 - 0.024) * moving + dip * 0.66
    key(
        root,
        "location",
        Vector(origin) + orient @ Vector((sway, -d, rise - 0.028)) * scale,
    )
    root.rotation_euler.z = yaw
    torso = parts("Torso")
    key(torso, "location", (0, 0, 2.1 + breathing))
    key(
        torso,
        "rotation_euler",
        (
            0.055 * moving + nod * 0.35,
            -0.034 * sin(cycle) * moving + 0.042 * wave,
            0.077 * cos(cycle) * moving + 0.28 * turn + 0.13 * greet,
        ),
    )
    if main:
        pitch = curve(
            f,
            (1, 0.025),
            (26, -0.06),
            (46, 0.02),
            (59, -0.18),
            (73, -0.032),
            (99, -0.05),
            (131, 0),
            (150, -0.045),
        )
        tilt = curve(
            f,
            (1, 0),
            (35, 0.02),
            (59, -0.21),
            (75, -0.08),
            (95, 0.115),
            (115, 0.07),
            (138, 0),
        )
        look = turn
    else:
        pitch = -0.03 + 0.04 * sin(0.14 * f)
        tilt = 0.075 * sin(0.093 * f)
        look = (
            curve(f, (1, 0.03), (26, 0.57), (60, 0.76), (88, 0.19), (130, -0.16))
            if friend
            else 0.36 + 0.14 * sin(0.076 * f)
        )
    key(
        parts("Head"),
        "rotation_euler",
        (
            pitch + nod - 0.03 * moving + 0.016 * sin(2 * cycle - 0.5) * moving,
            tilt + 0.015 * sin(cycle) * moving,
            look - 0.038 * cos(cycle) * moving,
        ),
    )
    blink = max(curve(f, (k - 3, 0), (k, 1), (k + 1, 1), (k + 5, 0)) for k in blinks)
    surprise = (
        curve(f, (36, 0), (52, 1), (70, 0.19), (84, 0), (113, 0.35), (127, 0))
        if main
        else 0
    )
    for j, side in enumerate(("R", "L")):
        sign = 2 * j - 1
        eye = parts("Eye." + side)
        key(
            eye,
            "scale",
            (
                1 + 0.055 * blink,
                1,
                (1 - 0.81 * blink) * (1 + surprise * (0.32 if j == 0 else 0.19)),
            ),
        )
        key(
            eye,
            "location",
            (
                sign * 0.211,
                -0.738,
                0.645 - 0.025 * blink + surprise * (0.052 if j == 0 else 0.03),
            ),
        )
        key(eye, "rotation_euler", (0, sign * surprise * 0.16, 0))
        # Rigid trousers aim at the planted shoe. Counter-rotate the ankle so
        # the sole is flat on contact and lift only the swinging foot.
        dist, lift, progress = feet[j]
        hip = parts("Hip." + side)
        foot = parts("Foot." + side)
        # The solid trouser has no knee. Lift it together with the sneaker.
        key(hip, "location", (sign * 0.5, 0, 1.98 + 0.11 * lift))
        v = Vector((-sway, d - dist, -1.58 - rise + 0.055 * lift))
        angle = atan2(v.y, -v.z)
        roll = atan2(-v.x, (v.y * v.y + v.z * v.z) ** 0.5)
        rotation = Matrix.Rotation(angle, 3, "X") @ Matrix.Rotation(roll, 3, "Y")
        key(hip, "rotation_euler", rotation.to_euler())
        key(foot, "location", rotation.transposed() @ v)
        toe = 0.098 * lift * cos(pi * progress)
        key(
            foot,
            "rotation_euler",
            (rotation.transposed() @ Matrix.Rotation(toe, 3, "X")).to_euler(),
        )
        # Opposite shoulder leads. Delayed backswing and a high double wave.
        swing = sign * 0.31 * cos(cycle - 0.30) * moving
        gesture = wave if j == 0 else greet
        blend = min(1, abs(gesture) * 1.3)
        key(
            parts("Shoulder." + side),
            "rotation_euler",
            (
                swing - 0.36 * blend - 0.038 * sin(f * 0.123 + j),
                -sign * (0.063 + 0.041 * moving + gesture),
                sign * 0.085 * blend,
            ),
        )
    return (
        Vector(origin) + orient @ Vector((0, -d, 0)) * scale
    )  # Track travel, not the side-to-side hip motion.


def camera():
    # Pull back with the feet, arc toward the greeting, then push in for the nod.
    yaw = curve(f, (1, 0.33), (44, 0.24), (83, -0.082), (115, -0.14), (150, 0.235))
    dist = curve(
        f,
        (1, 6.12),
        (38, 6.62),
        (65, 5.44),
        (88, 7.14),
        (121, 7.14),
        (135, 5.25),
        (150, 6.43),
    )
    x = curve(
        f,
        (1, -0.28),
        (44, -1.02),
        (66, -0.83),
        (83, -1.28),
        (122, -1.20),
        (136, 0.055),
        (150, 0.23),
    )
    z = curve(
        f,
        (1, 3.8),
        (38, 3.5),
        (68, 3.94),
        (90, 3.64),
        (117, 3.61),
        (135, 4.13),
        (150, 3.51),
    )
    h = curve(
        f,
        (1, 2.54),
        (42, 2.14),
        (73, 3.6),
        (93, 2.81),
        (117, 2.87),
        (135, 3.9),
        (150, 2.39),
    )
    aim = Vector((hero.x + x, hero.y, z))
    cam = sc.camera
    pos = Vector((aim.x + dist * sin(yaw), aim.y - dist * cos(yaw), h))
    key(cam, "location", pos)
    key(cam, "rotation_euler", (aim - pos).to_track_quat("-Z", "Y").to_euler())


for name in ("Eli", "Crowd", "Passer"):
    # Keep the original dark lip stroke only. No viseme keys on silent actors.
    for o in obj[name + ".Mouth"].children:
        if o.type == "MESH":
            o.hide_render = o.hide_viewport = True

for f in range(1, 151):
    t = min((f + 7) / 13, 6) if f <= 130 else (f - 130) / 13
    # Second walk starts on the last planted stance of the first.
    if f <= 130:
        hero = pose("Eli", (0, 0, 0), 0.099, t, 6, 0.83, (24, 48, 79, 119, 144))
    else:
        origin = Matrix.Rotation(0.099, 3, "Z") @ Vector((0, -5 * 0.83, 0))
        hero = pose("Eli", origin, 0.099, t, 5, 0.83, (24, 48, 79, 119, 144))
    pose("Crowd", (-4.99, 1.08, 0), 0.19, (f + 5) / 15, 7, 0.72, (19, 68, 124))
    pose("Passer", (9.2, -0.85, 0), -1.54, (f - 16) / 14, 12, 0.77, (36, 102, 134))
    camera()
for action in bpy.data.actions:
    for channel in action.fcurves:
        for point in channel.keyframe_points:
            point.interpolation = "LINEAR"
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
