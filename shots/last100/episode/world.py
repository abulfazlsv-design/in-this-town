"""Reblock the original six V4 buildings in a walkable district. All lengths in rig units."""

from math import pi, sin, cos
import bpy
from mathutils import Vector
from cast import shape, sc, add, fabric, paint
from camera import INK, ink

WHITE = "fff7e7"
INKBLUE = "142b49"
AQUA = "20b9b8"
GOLD = "ffbd38"
RED = "ec4450"
WOOD = "bb6e42"
SKY = "7acdf7"


def box(x, y, z, w, d, h, c, r=0.04, name="Set", p=None, rot=(0, 0, 0)):
    return shape(name, p, (x, y, z), (w, d, h), c, r, rot)


def orb(x, y, z, w, d, h, c, p=None, name="Detail"):
    return box(x, y, z, w, d, h, c, None, name, p)


def sign(t, x, y, z, size, c=WHITE, p=None, rot=(pi / 2, 0, 0)):
    font = bpy.data.curves.new("Lettering", "FONT")
    font.font = bpy.data.fonts["Poppins Bold"]
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.body = t
    font.size = size
    font.resolution_u = 5
    if c not in INK:
        INK[c] = ink("Letter " + c, c)
    font.materials.append(INK[c])
    o = add("Sign " + t, font, p, (x, y, z))
    o.rotation_euler = rot
    o.visible_shadow = False
    return o


def tree(x, y, s=1):
    box(x, y, s * 2, 0.52, 0.52, s * 4, "82452c", 0.19)
    for k in range(5):
        orb(
            x + s * cos(1.43 * k),
            y + 0.65 * sin(1.7 * k),
            s * (4.4 + 0.32 * k),
            2.65 * s,
            2.4 * s,
            2.6 * s,
            ["298d73", "70c84f", "329f63", "47b45e", "94d942"][k],
        )


def lamp(x, y):
    box(x, y, 0.37, 0.59, 0.59, 0.74, INKBLUE, 0.16)
    box(x, y, 3.54, 0.21, 0.21, 6.6, INKBLUE)
    box(x, y, 6.95, 1.98, 0.24, 0.21, INKBLUE, p=None, rot=(0, -0.17, 0))
    box(x + 0.97, y, 7.05, 1.1, 0.65, 0.25, INKBLUE, 0.1)
    box(x + 0.97, y, 6.9, 0.9, 0.52, 0.135, "ffeb9d")


def car(x, y, c):
    box(x, y, 1.07, 6.55, 3.08, 1.39, c, 0.43, "Parked car")
    box(x - 0.37, y, 1.98, 3.92, 2.79, 1.8, c, 0.56)
    for side in (-1, 1):
        for i in (-1, 1):
            box(
                x - 0.35 + i * 0.85,
                y + side * 1.382,
                2.12,
                1.54,
                0.087,
                0.89,
                "234664",
                0.04,
            )
            orb(x + i * 2.08, y + side * 1.42, 0.707, 1.4, 0.65, 1.4, "1a2233")
            orb(x + i * 2.08, y + side * 1.72, 0.707, 0.79, 0.099, 0.79, "c5d8e1")
            box(
                x + i * 3.23,
                y + side * 0.9,
                1.28,
                0.13,
                0.66,
                0.36,
                WHITE if i > 0 else RED,
            )
        box(x - 0.37 + side * 1.93, y, 2.13, 0.1, 2.28, 0.88, "234664")
        box(x + side * 3.24, y, 0.79, 0.18, 2.65, 0.21, WHITE)


def city():
    # Keep meshes in facade groups, translate the roof and shutters with the house.
    groups = [
        (28, 96, -4.75),
        (96, 186, 19.5),
        (186, 252, -19),
        (252, 318, 4.35),
        (318, 363, -27.5),  # Block.363 onwards is a separate brick wall
        (1688, 1777, 47),
    ]
    remove = []
    pieces = [[] for row in groups]
    footprints = []
    for o in list(sc.objects):
        if (
            o.parent
            or o.type not in ["MESH", "CURVE", "FONT"]
            or o.name.startswith(("Cumulus", "Ball."))
            and (o.name.startswith("Cumulus") or int(o.name[5:]) >= 19)
        ):
            continue
        if o.name.startswith("Gable"):
            pieces[int(o.name.split(".")[1]) if "." in o.name else 0].append(o)
            continue
        if o.name.startswith("Block."):
            n = int(o.name[6:])
            k = next(
                (k for k, (a, b, _) in enumerate(groups) if a <= n < b),
                0 if 1671 <= n <= 1687 else -1,
            )
            if k >= 0 and not (
                o.dimensions.z < 0.035 and o.dimensions.y < 0.032 and o.dimensions.x > 4
            ):
                pieces[k].append(o)
                continue
        remove.append(o)
    bpy.data.batch_remove(ids=remove)
    palette = [RED, AQUA, "fc835b", "8e61cd", "128476", "3851a0"]
    for k, (a, b, x) in enumerate(groups):
        block = sc.objects["Block.%03d" % a]
        w = block.dimensions.x
        delta = Vector((x, 8.7, block.dimensions.z * 0.5)) - block.location
        for o in pieces[k]:
            o.location += delta
        # Check actual geometry, including the offset roof meshes. Origins
        # and main wall widths alone miss pieces projecting into adjacent lots.
        extents = [
            (o.matrix_world @ Vector(v)).x + delta.x
            for o in pieces[k]
            for v in o.bound_box
        ]
        footprints.append((min(extents), max(extents)))
        shade = palette[k]
        box(x, 5.25, 2.37, w - 0.12, 0.78, 4.68, shade, 0.075, "Shop")
        for side in (-1, 1):
            box(x + side * w * 0.242, 4.78, 1.97, w * 0.43, 0.21, 3.48, WHITE)
            box(x + side * w * 0.242, 4.65, 2.04, w * 0.385, 0.09, 3.05, "7ad4e5")
            box(x + side * w * 0.242, 4.55, 1.29, w * 0.39, 0.08, 0.096, WHITE)
            box(x + side * 0.39, 4.50, 1.8, 0.11, 0.14, 0.62, GOLD)
        box(x, 4.68, 5.17, w, 0.57, 1.27, shade, 0.12)
        sign(
            ["SUNNY  BUNS", "PARK  BOOKS", "CITRUS", "BLOOM", "GROVE", "METRO"][k],
            x,
            4.37,
            5.16,
            0.85,
        )
        for t in range(11):
            box(
                x + (t - 5) * w / 11,
                4.15,
                4.09,
                w / 11 - 0.01,
                1.52,
                0.23,
                shade if t % 2 else WHITE,
                0.055,
                rot=(0.27, 0, 0),
            )
        if k % 2 == 0:
            box(x, 4.98, 7.3, w - 0.5, 1.85, 0.29, WHITE)
            for i in range(-6, 7):
                box(x + i * 0.46, 4.12, 7.89, 0.072, 0.072, 1.16, INKBLUE)
            box(x, 4.12, 8.45, 6, 0.1, 0.11, INKBLUE)
    footprints.append((24.5, 39.5))
    spans = sorted(footprints)
    gap = min(right[0] - left[1] for left, right in zip(spans, spans[1:]))
    if gap < 0.25:
        raise ValueError(f"Overlapping buildings: {spans}")
    sc["facade_gap"] = gap
    print("Facade gap", gap)
    box(0, 0, -0.29, 188, 140, 0.39, "78ae8a", 0)
    box(0, -6.1, -0.052, 170, 12.2, 0.104, "525d76", 0, "Main street")
    # Perpendicular road sections meet at the edge, never occupying the same plane.
    for x in [-12, 12]:
        for y in [28, -40.2]:
            box(x, y, -0.052, 6.25, 56, 0.104, "525d76", 0)
        for j in range(10):
            box(x, -11.43 + j * 1.17, 0.003, 3.7, 0.52, 0.006, WHITE, 0)
    for x in range(-67, 70, 4):
        if min(abs(x - 12), abs(x + 12)) > 3:
            box(x, -6.25, 0.004, 2.13, 0.16, 0.008, GOLD, 0)
    for start, end in [(-68, -15.16), (-8.84, 8.84), (15.16, 68)]:
        for y in (2.79, -15):
            mid = (start + end) / 2
            box(mid, y, -0.05, end - start, 5.55, 0.112, "edd6bd", 0)
            for j in range(round((end - start) / 2)):
                box(
                    start + 1 + j * 2,
                    y + (-2.51 if y > 0 else 2.51),
                    0.027,
                    1.963,
                    0.4,
                    0.06,
                    "fff2d6",
                    0.018,
                )
    for k, x in enumerate([-39, -31.6, -16.2, -8.7, 8.1, 16.3, 23.98, 41.36, 51.25]):
        tree(x, 3.34, 0.83 + 0.17 * (k % 3))
        if k % 2 == 0:
            lamp(x + 0.73, 1.05)
    for x, y, c in [
        (-23, -2, "ffa02e"),
        (22, -1.89, "e64956"),
        (-17, -10, "3fd7c2"),
        (41, -10, "fdc22e"),
        (33, -10, "5977ca"),
    ]:
        car(x, y, c)
    for i, x in enumerate([-52, -42, -32, -22, -3, 6, 21, 30, 39, 48, 57]):
        h = 12 + ((i * 7) % 17)
        y = 20 + (i % 3) * 3
        box(x, y, h / 2, 8, 7, h, ["96acd2", "d07366", "72c2cb", "ffcf88"][i % 4], 0.15)
        box(x, y, h + 0.18, 8.46, 7.44, 0.38, WHITE)
        for n in range(3, h - 1, 4):
            for j in (-1, 0, 1):
                box(x + 2.42 * j, y - 3.55, n, 1.84, 0.13, 2.38, "baf1fe")
    box(32, 9, 7.5, 15, 7, 15, "e9f8ff", 0.22)
    for x in (27, 32, 37):
        for z in (9, 12.5):
            box(x, 5.34, z, 4.5, 0.4, 2.7, "5fb9d8")
    box(32, 5.22, 3.12, 8, 0.56, 6.24, "183654")
    for s in (-1, 1):
        box(32 + s * 4.77, 4.82, 3, 1.48, 0.19, 5.85, "99d8e4")
        box(
            26.65,
            4.73,
            6.46,
            1.65 if s == 1 else 0.61,
            0.25,
            0.61 if s == 1 else 1.65,
            RED,
        )
    box(32, 4.6, 6.43, 8.8, 0.86, 1.6, "11898f")
    sign("HOSPITAL", 32, 4.14, 6.43, 1.18)


def room(x, wall, trim, floor):
    box(x, 1, -0.112, 35, 27, 0.224, floor, 0)
    box(x, 6, 10, 34, 0.48, 20, wall)
    box(x, 5.57, 10.45, 34, 0.28, 0.46, trim)
    box(x, 5.64, 1.32, 34, 0.18, 2.64, trim)
    box(x, 5.45, 2.66, 34, 0.18, 0.13, WHITE)
    for i in [-9, -5, 5, 9]:
        box(x + i, 5.48, 6.45, 3.87, 0.28, 5.65, WHITE)
        box(x + i, 5.29, 6.45, 3.49, 0.12, 5.28, SKY)
        box(x + i, 5.17, 6.45, 0.125, 0.11, 5.32, WHITE)
        box(x + i, 5.16, 6.45, 3.49, 0.1, 0.125, WHITE)
        box(x + i, 5, 3.59, 4.1, 0.91, 0.2, WHITE)


def burger(x, y, z, s=1):
    for i, (w, h, c) in enumerate(
        [
            (1.4, 0.44, "e78324"),
            (1.55, 0.27, "7bbb3a"),
            (1.34, 0.48, "773b19"),
            (1.48, 0.25, GOLD),
            (1.4, 0.65, "ffb649"),
        ]
    ):
        orb(x, y, z + s * (0.15 + i * 0.216), s * w, s * w, s * h, c)
    for i in range(6):
        orb(
            x + 0.42 * s * cos(i),
            y + s * 0.39 * sin(i),
            z + 1.23 * s,
            0.07,
            0.095,
            0.044,
            WHITE,
        )


def interiors():
    room(120, "ffd785", "d74546", "f5ddbd")
    for i in range(-4, 5):
        box(120 + i * 1.85, 4.58, 8, 1.841, 1.6, 0.59, WHITE if i % 2 else RED, 0.13)
    box(120, 4.86, 6.51, 7.2, 0.41, 1.92, RED, 0.28)
    sign("SUNNY BUNS", 120, 4.6, 6.5, 0.99)
    box(120, 1, 1.32, 3.05, 5, 2.64, "d74249")
    box(120, 1, 2.72, 3.3, 5.18, 0.24, WHITE)
    for j in range(3):
        box(120, j * 1.48 - 0.55, 2.87, 1.81, 1.35, 0.09, INKBLUE)
        burger(120, j * 1.48 - 0.55, 2.95, 0.79 - 0.09 * j)
    for x in (114, 126):
        box(x, 4, 0.85, 3, 1.52, 1.7, "ce4750", 0.29)
        box(x, 4.6, 1.56, 3, 0.53, 2.48, "c23848", 0.21)
    room(220, "fce7ac", "c98c5d", "e9b880")
    box(220, 4.93, 4.46, 11.9, 0.36, 6.42, WOOD)
    box(220, 4.68, 4.46, 11.44, 0.22, 6.05, "22776d")
    sign("MY FIVE-YEAR PLAN", 221.26, 4.5, 6.77, 0.729)
    # Chalk diagrams: crowned burger on a rocket to a cheese moon.
    for i in range(3):
        x = 217.05 + i * 3.05
        box(x, 4.46, 4.14, 2.78, 0.09, 3.73, "fff4bf")
        if i == 0:
            burger(x, 4.22, 3.38, 1.15)
        if i == 1:
            orb(x, 4.28, 4.2, 1.13, 0.3, 2.35, RED)
            orb(x, 4.1, 4.3, 0.73, 0.11, 0.73, SKY)
            for k in (-1, 1):
                box(
                    x + 0.54 * k,
                    4.25,
                    3.47,
                    0.36,
                    0.19,
                    1,
                    GOLD,
                    0.1,
                    rot=(0, -0.5 * k, 0),
                )
            orb(x, 4.21, 2.97, 0.65, 0.12, 0.87, "ff8c17")
        if i == 2:
            orb(x, 4.26, 4.15, 2.42, 0.21, 2.42, GOLD)
            for dx, dz in ((0.23, 0.25), (-0.49, -0.41), (-0.41, 0.4), (0.59, -0.28)):
                orb(x + dx, 4.08, 4.15 + dz, 0.45, 0.16, 0.45, "cd731c")
    for x in (215, 225):
        box(x, -2, 2.09, 3.86, 1.33, 0.23, WOOD)
        for side in (-1, 1):
            box(x + side * 1.63, -2, 1, 0.21, 0.67, 2, INKBLUE)
        for j in range(4):
            box(x, -2, 2.32 + 0.17 * j, 1.43, 0.88, 0.15, [RED, WHITE, AQUA, GOLD][j])
    room(320, "d6f1ff", "55b8c5", "a9ccd7")
    box(320, 5.14, 6.25, 4.9, 0.47, 1.67, "0c7994", 0.24)
    sign("WARD   07", 320, 4.83, 6.25, 0.77)
    for z in [2.4, 2.88]:
        box(322.54, 2.23, z, 4.42, 3.18, 0.47, "ecffff" if z > 2.5 else "41819e", 0.16)
    box(322.54, 3.6, 3.6, 4.36, 0.74, 1.86, WHITE, 0.26)
    box(322.54, 1.25, 3.24, 4.44, 1.68, 0.37, "41d1ce", 0.16)
    for side in [-1, 1]:
        box(322.54 + side * 1.82, 2.16, 1.13, 0.28, 2.74, 2.2, INKBLUE)
        orb(322.54 + side * 1.82, 1, 0.32, 0.6, 0.35, 0.64, INKBLUE)
    box(325, 2, 3.45, 0.13, 0.16, 6.62, "b6cadd")
    box(324.65, 2, 6.68, 0.96, 0.2, 0.17, WHITE)
    box(324.55, 2, 5.86, 0.95, 0.27, 1.25, "69c7e5", 0.13)
    box(324.55, 1.82, 5.86, 0.52, 0.08, 0.19, WHITE)
    box(324.55, 1.81, 5.86, 0.19, 0.09, 0.52, WHITE)
    box(317, 3.6, 4.31, 3.5, 0.51, 2.44, WHITE, 0.2)
    box(317, 3.24, 4.31, 3.1, 0.28, 2.07, INKBLUE)
    for k, v in enumerate([0, 0, 0.25, -0.53, 0.84, -0.28, 0, 0, 0]):
        box(315.84 + k * 0.28, 3.06, 4.28 + v, 0.25, 0.08, 0.15, "6dffac")
    room(420, "ffe3b2", "df9a6d", "f6b988")
    box(420, 3.8, 1.35, 10, 2.19, 2.7, "e6755b", 0.42)
    box(420, 4.6, 2.68, 10, 0.88, 2.51, "e87855", 0.3)
    for i in [-1, 1]:
        box(420 + 3.46 * i, 3, 2.87, 2, 1, 1.82, GOLD, 0.27, rot=(0, i * 0.34, 0))
    sign("HOME", 420, 5.15, 6, 0.92, "c05237")
    box(520, 5, -0.15, 75, 60, 0.3, "60bf65", 0)
    for y in (-3, 2, 11):
        box(520, y, 0.009, 50, 0.12, 0.014, WHITE)
    for side in (-1, 1):
        box(520 + side * 6, 7, 3, 0.21, 0.23, 6, WHITE)
    box(520, 7, 6, 12.21, 0.23, 0.22, WHITE)
    for i in range(-6, 7):
        box(520 + i, 7.1, 3, 0.049, 0.05, 6, WHITE)
    for j in range(6):
        box(520, 7.1, j + 0.26, 12, 0.05, 0.05, WHITE)
    for i in range(-6, 7):
        tree(520 + i * 4.4, 14 + sin(i), 1.2 + 0.22 * cos(i))
