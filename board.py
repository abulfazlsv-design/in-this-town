"""Bildmanus med tre klipp. Starta via town.py board."""

import sys, math, random
from pathlib import Path
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from scene import (
    b,
    sc,
    box,
    attach,
    material,
    pivot,
    aim,
    cam,
    job,
    p,
    ink,
    white,
    gold,
)
from mathutils import Vector

red = "E92E46"
pink = "FF619F"
aqua = "29DFCA"
black = "180F22"
cream = "FFF6E6"
blue = "202953"
rng = random.Random(18)


def ball(parent, pos, size, c, tilt=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14)
    obj = b.context.object
    obj.scale = size
    obj.rotation_euler.y = tilt
    obj.data.materials.append(material(c))
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return attach(obj, parent, pos)


def tube(parent, points, r, c, taper=False):
    data = b.data.curves.new("Form", "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = r
    data.bevel_resolution = 3
    data.use_fill_caps = True
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for i, (pt, v) in enumerate(zip(spline.bezier_points, points)):
        pt.co = v
        pt.handle_left_type = pt.handle_right_type = "AUTO"
        if taper:
            pt.radius = [0.52, 1, 0.04][i]
    obj = b.data.objects.new("Form", data)
    sc.collection.objects.link(obj)
    data.materials.append(material(c))
    return attach(obj, parent, (0, 0, 0))


def label(parent, pos, text, c, size):
    data = b.data.curves.new(text, "FONT")
    data.body = text
    data.align_x = data.align_y = "CENTER"
    data.size = size
    data.extrude = 0.013
    o = b.data.objects.new(text, data)
    sc.collection.objects.link(o)
    o.rotation_euler.x = pi / 2
    data.materials.append(material(c))
    return attach(o, parent, pos)


def ring(parent, pos, r, width, c):
    b.ops.mesh.primitive_torus_add(
        major_radius=r, minor_radius=width, major_segments=48, minor_segments=16
    )
    o = b.context.object
    o.data.materials.append(material(c))
    for poly in o.data.polygons:
        poly.use_smooth = True
    return attach(o, parent, pos)


def donut(parent, pos, size=1):
    o = pivot(parent, *pos)
    o.scale = (size,) * 3
    ring(o, (0, 0, 0), 0.43, 0.22, "CD6925")
    ring(o, (0, 0, 0.094), 0.43, 0.21, pink)
    for i in range(44):
        a = i * 2.4
        r = rng.uniform(0.31, 0.55)
        z = 0.098 + math.sqrt(0.21**2 - (r - 0.43) ** 2)
        box(
            o,
            (r * cos(a), r * sin(a), z),
            (0.094, 0.032, 0.035),
            [gold, cream, aqua, blue][i % 4],
            0.014,
        ).rotation_euler.z = i
    return o


# Namn, hud, hår, tyg och accentfärg
cast = {
    "Mira": ("FFBF84", "652537", cream, "FF5263"),
    "Kim": ("B76B43", "241426", "7040CE", aqua),
    "Rio": ("FFBC79", "422134", red, cream),
}


def portrait(h, name, mood, look):
    skin, hair, cloth, accent = cast[name]
    box(h, (0, 0, 0), (1.54, 1.32, 1.34), skin, 0.34)
    for d in (-1, 1):
        x = 0.30 * d
        shock = mood == "shock"
        s = 0.23 if shock else 0.18
        ball(h, (x, -0.657, 0.043), (0.193, 0.047, s), cream)
        ball(
            h,
            (x + look, -0.697, 0.036),
            (0.083 if shock else 0.115, 0.031, 0.13),
            black,
        )
        ball(h, (x + look - 0.035, -0.724, 0.10), (0.036, 0.015, 0.04), cream)
        ball(h, (d * 0.47, -0.653, -0.145), (0.105, 0.017, 0.041), "F07C64")
        z = 0.32 + (0.05 if shock else 0.06 * d)
        tube(
            h,
            [
                (x - 0.18 * d, -0.678, z - 0.078),
                (x, -0.685, z),
                (x + 0.18 * d, -0.66, z - 0.05),
            ],
            0.046,
            hair,
        )
        if name == "Kim":
            tube(
                h,
                [
                    (x + 0.11 * d, -0.69, 0.13),
                    (x + 0.19 * d, -0.68, 0.17),
                    (x + 0.24 * d, -0.68, 0.22),
                ],
                0.023,
                black,
            )
    if shock:
        ball(h, (0, -0.669, -0.263), (0.215, 0.045, 0.19), "40142B")
        ball(h, (0, -0.708, -0.343), (0.127, 0.017, 0.065), "FF6583")
    elif mood == "grit":
        box(h, (0, -0.675, -0.246), (0.53, 0.05, 0.19), black, 0.024)
        box(h, (0, -0.708, -0.245), (0.477, 0.03, 0.127), cream, 0.014)
        box(h, (0, -0.726, -0.245), (0.475, 0.012, 0.014), black)
    else:
        tube(
            h,
            [(-0.255, -0.68, -0.207), (0.03, -0.68, -0.306), (0.278, -0.68, -0.15)],
            0.035,
            black,
        )
    ball(h, (0, 0.15, 0.44), (0.92, 0.84, 0.59), hair)
    for d in (-1, 1):
        ball(h, (d * 0.752, 0.06, 0.24), (0.145, 0.53, 0.49), hair)
    if name == "Kim":
        for d in (-1, 1):
            for i in range(9):
                ball(
                    h,
                    (
                        d * (0.88 + 0.21 * cos(i * 2)),
                        0.22 + 0.25 * sin(i),
                        0.6 + 0.27 * sin(i * 2),
                    ),
                    (0.35, 0.38, 0.34),
                    hair,
                )
            ring(h, (d * 0.8, -0.25, -0.28), 0.136, 0.032, gold).rotation_euler.x = (
                pi / 2
            )
        for i in range(7):
            ball(
                h,
                ((i - 3) * 0.214, -0.45, 0.64 + 0.066 * cos(i)),
                (0.2, 0.25, 0.203),
                hair,
            )
    else:
        for i in range(9):
            x = (i - 4) * 0.183
            tube(
                h,
                [
                    (x * 0.58, 0.05, 0.74),
                    (x, -0.52, 0.79 + 0.09 * sin(i)),
                    (x - 0.19, -0.777, 0.43 + 0.14 * cos(i * 1.6)),
                ],
                0.204,
                hair if i % 3 else "793337",
                True,
            )
            if name == "Rio":
                tube(
                    h,
                    [
                        (x * 0.43, 0.08, 0.51),
                        (x, 0.0, 0.98),
                        (x * 1.48 + 0.22, 0.15, 1.32 + 0.16 * sin(i)),
                    ],
                    0.26,
                    hair,
                    True,
                )
        if name == "Mira":
            box(h, (0, 0, 1.006), (1.61, 1.41, 0.4), cream, 0.15)
            for i in range(8):
                ball(
                    h,
                    (0.61 * cos(i * pi / 4), 0.52 * sin(i * pi / 4), 1.32),
                    (0.47, 0.48, 0.42),
                    cream,
                )
            ball(h, (0, 0, 1.5), (0.75, 0.72, 0.44), cream)
            box(h, (0, -0.714, 1.01), (1.4, 0.03, 0.071), red)


def player(name, mood, pos, yaw, look):
    skin, hair, c, a = cast[name]
    root = pivot(None, *pos)
    root.name = name
    root.rotation_euler.z = yaw
    torso = pivot(root, 0, 0, 2.04)
    box(torso, (0, 0, 0.97), (1.91, 0.99, 1.97), c, 0.073)
    box(torso, (0, 0, 0.131), (1.94, 1.01, 0.22), a, 0.04)
    ring(torso, (0, 0, 1.938), 0.51, 0.101, a)
    h = pivot(torso, 0, 0, 2.68)
    portrait(h, name, mood, look)
    arms = []
    legs = []
    for d in (-1, 1):
        leg = pivot(root, d * 0.484, 0, 2.04)
        legs.append(leg)
        box(leg, (0, 0, -0.89), (0.947, 0.98, 1.815), blue, 0.049)
        box(leg, (d * 0.47, 0, -0.88), (0.035, 0.135, 1.69), a)
        box(leg, (0, -0.09, -1.806), (0.954, 1.19, 0.385), c, 0.07)
        box(leg, (0, -0.09, -1.972), (0.968, 1.215, 0.133), cream, 0.044)
        arm = pivot(torso, 1.42 * d, 0, 1.55)
        arms.append(arm)
        box(arm, (0, 0, -0.315), (0.917, 1, 1.48), a if name == "Rio" else c, 0.077)
        box(arm, (0, 0, -0.9), (0.937, 1.014, 0.18), a, 0.03)
        box(arm, (0, 0, -1.302), (0.87, 0.916, 0.542), skin, 0.089)
        if name == "Mira":
            for j in range(3):
                ball(
                    torso,
                    (d * 0.43, -0.503, 0.49 + j * 0.39),
                    (0.073, 0.035, 0.073),
                    ink,
                )
        if name == "Kim":
            tube(
                torso,
                [
                    (d * 0.32, -0.49, 1.88),
                    (d * 0.27, -0.55, 1.56),
                    (d * 0.31, -0.57, 1.25),
                ],
                0.033,
                cream,
            )
        if name == "Rio":
            box(torso, (d * 0.093, -0.503, 0.99), (0.03, 0.025, 1.74), a)
    if name == "Rio":
        label(torso, (0.49, -0.526, 1.25), "R", cream, 0.68)
        for i in range(5):
            ball(torso, (0, -0.529, 0.41 + i * 0.31), (0.046, 0.025, 0.046), cream)
    if name == "Kim":
        box(torso, (0, -0.51, 0.645), (1.42, 0.09, 0.63), "52259C")
        label(torso, (0, -0.566, 0.67), "07", cream, 0.46)
    return torso, h, arms, legs


def set_design(n):
    box(None, (0, 0, -0.17), (60, 60, 0.34), ["FFCE9A", "9ABFD3", "35466D"][n])
    if n == 0:
        box(None, (0, 5, 4), (25, 0.25, 15), "46BCB9")
        for i in range(-9, 10):
            box(None, (i, 4.76, 4), (0.05, 0.05, 12), "74D7C6")
        for j in (1, 2.4, 3.8):
            box(None, (0, 4.13, j), (17, 1.33, 0.15), "AB5634")
            for i in range(-6, 7):
                ball(None, (i * 1.12, 3.86, j + 0.31), (0.49, 0.39, 0.31), "EF9D46")
                for k in (-1, 0, 1):
                    ball(
                        None,
                        (i * 1.12 + k * 0.19, 3.626, j + 0.46),
                        (0.052, 0.105, 0.112),
                        "FFE299",
                        0.48,
                    )
        box(None, (0, 4.19, 8.18), (6.4, 0.37, 1.12), "FF5971", 0.18)
        label(None, (0, 3.97, 8.18), "DONUT   CLUB", cream, 0.65)
        box(None, (0, -1.91, 1.18), (15, 1.43, 2.36), "DE534A")
        box(None, (0, -1.91, 2.42), (15, 1.53, 0.21), "FFE3BA")
    elif n == 1:
        box(None, (0, 5, 5), (40, 0.3, 11), "F6D38A")
        for i in range(-10, 11):
            x = i * 1.55
            box(None, (x, 4, 3.31), (1.54, 1.47, 6.62), blue)
            box(
                None,
                (x, 3.25, 3.31),
                (1.48, 0.13, 6.5),
                ["2694B9", "3CACE3", "2A82AF"][i % 3],
            )
            for j in range(4):
                box(None, (x, 3.17, 5.51 + j * 0.16), (0.88, 0.05, 0.061), blue)
            box(None, (x + 0.51, 3.13, 3.17), (0.18, 0.16, 0.68), cream)
            label(None, (x, 3.16, 4.89), str(108 + i), white, 0.37)
        for i in range(-6, 7):
            for j in range(-5, 3):
                if (i + j) % 2:
                    box(
                        None,
                        (i * 1.8, j * 1.8, -0.009),
                        (1.796, 1.796, 0.02),
                        "DCEAF1",
                        0,
                    )
    else:
        for i in range(-12, 13):
            height = rng.uniform(3, 10)
            x = i * 2.35
            box(None, (x, 12, height / 2 - 3), (2.3, 3, height), blue)
            for k in range(int(height)):
                for d in (-1, 1):
                    box(
                        None,
                        (x + d * 0.49, 10.45, k - 2.59),
                        (0.58, 0.14, 0.56),
                        rng.choice([gold, "E48994", "68599D"]),
                    )
        for i in range(-10, 11):
            box(None, (i * 1.7, 4, 1), (0.1, 0.1, 2), ink)
        for z in (0.5, 1.1, 2):
            box(None, (0, 4, z), (40, 0.12, 0.1), ink)
        ball(None, (14, 18, 14), (2.7, 1, 2.7), "FFEAA1")
        sc.world.color = (0.99, 0.37, 0.31)
    for pos, power, tint, size in [
        ((3, -5, 9), 1030, (1, 0.87, 0.75), 5),
        ((-4, 1, 7), 760, (1, 0.61, 0.32) if n == 2 else (0.63, 0.93, 1), 3),
    ]:
        b.ops.object.light_add(type="AREA", location=pos)
        l = b.context.object
        l.data.energy = power
        l.data.color = tint
        l.data.size = size
        aim(l, (0, 0, 3))


def stage(n, u):
    set_design(n)
    beat = sin(pi * u)
    if n == 0:
        body, h, arms, legs = player("Mira", "shock", (0, 0, 0), -0.1, 0.036)
        body.rotation_euler.x = -0.14 * beat
        h.rotation_euler.y = 0.15 * beat
        for d, arm in zip((-1, 1), arms):
            arm.rotation_euler = (-0.74, -d * (0.43 + 1.56 * beat), 0)
        pastry = donut(None, (0.63, -1.86, 2.77 + 1.04 * beat), 0.94)
        pastry.rotation_euler = (1.03, 0.22, 0.52 * u)
        view = (1.28, -8.7 + u, 4.44)
        target = (0, 0, 4.41)
        roll = -0.07
    elif n == 1:
        for d, name in [(-1, "Kim"), (1, "Rio")]:
            body, h, arms, legs = player(
                name,
                "grit" if d < 0 else "shock",
                (d * 1.97, d * 0.38, 0.48 * beat),
                -d * 0.83,
                -d * 0.058,
            )
            body.rotation_euler.y = -d * 0.24 * beat
            h.rotation_euler.z = d * 0.38
            arms[int(d < 0)].rotation_euler.x = -1.24 - 0.63 * beat
            arms[int(d > 0)].rotation_euler = (-0.31, -d * 0.85, 0)
            legs[0].rotation_euler.x = 0.85 * beat
            legs[1].rotation_euler.x = -0.53 * beat
        pastry = donut(None, (0, -1.1, 4.4 + beat * 2.35))
        pastry.rotation_euler = (1.35, 0.2, u * 5)
        view = (1, -15.4 + u, 9.5)
        target = (0, 0, 3.3)
        roll = 0.14
    else:
        body, h, arms, legs = player("Rio", "grin", (0, 0, 0), -0.24, -0.05)
        h.rotation_euler = (0.16, -0.16, -0.1)
        arms[0].rotation_euler = (-0.33, 2.51 + 0.27 * beat, 0)
        arms[1].rotation_euler = (-0.12, -0.36, 0)
        legs[1].rotation_euler.y = -0.19
        pastry = donut(arms[0], (0, 0, -2.16), 1.13)
        pastry.rotation_euler = (pi / 2, 0, -0.18 + 0.28 * u)
        view = (-4.7, -11.3 + u, 1.02)
        target = (-0.37, 0, 3.43)
        roll = 0.055
    cam.location = view
    aim(cam, target)
    cam.rotation_euler.rotate_axis("Z", roll)
    cam.data.dof.focus_distance = (cam.location - Vector(target)).length
    cam.data.dof.aperture_fstop = 1.6
    cam.data.lens = [43, 34, 43][n]


if __name__ == "__main__":
    frame = int(sys.argv[-1])
    cuts = [0, 19, 33, 57]
    n = next(i for i in range(3) if cuts[i] <= frame < cuts[i + 1])
    stage(n, (frame - cuts[n]) / (cuts[n + 1] - cuts[n]))
    sc.cycles.samples = p["samples"]
    sc.cycles.max_bounces = 3
    sc.render.filepath = str(job.parent / f"preview-{n+1}.png")
    if p.get("archive"):
        assert not any(o.type == "MESH" and not o.data.vertices for o in sc.objects)
        print(
            "GEOMETRY",
            sum(o.type == "MESH" for o in sc.objects),
            "LIGHTS",
            sum(o.type == "LIGHT" for o in sc.objects),
        )
        b.ops.wm.save_as_mainfile(
            filepath=str(Path(__file__).parent / "assets" / f"Town-{n+1}.blend"),
            compress=True,
        )
    b.ops.render.render(write_still=True)
