"""Street dressing on the six original lots. No replacement street or sky."""

import bpy
from math import sin, cos, pi, tau
from mathutils import Vector
from world import box, orb, sign, WHITE, INKBLUE, RED, GOLD
from cast import add, fabric, paint
from hamster import stroke
from diner import bottle

GREEN = "009b55"
SUN = "ffce27"
BLACK = "161423"
TEAL = "077e78"
MELON = "ff6254"
WOOD = "ac5834"
CREAM = "ffe7ac"
LEAVES = ["177b43", "2eb064", "77bf35", "30924c", "96d849"]


def sheet(name, pts, faces, colours, indices, p=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts, [], faces)
    for c in colours:
        mesh.materials.append(fabric(c))
    for poly, index in zip(mesh.polygons, indices):
        poly.material_index = index
    return add(name, mesh, p, (0, 0, 0))


def flag(x, y, z, w):
    # Shared vertices at the saltire. Each triangle follows the same fabric ripple.
    def wave(u, v):
        return (
            x + w * u,
            y + 0.058 * w * sin(8 * u + 0.7 * v) * u,
            z + w * 0.5 * (v - 0.5) - 0.08 * w * u * u + 0.035 * w * sin(u * 7) * u,
        )

    verts = []
    faces = []
    shades = []

    def triangle(a, b, c, shade):
        def at(i, j):
            return tuple(
                a[k] + (b[k] - a[k]) * i / 8 + (c[k] - a[k]) * j / 8 for k in range(2)
            )

        points = {}
        for i in range(9):
            for j in range(9 - i):
                points[i, j] = len(verts)
                verts.append(wave(*at(i, j)))
        for i in range(8):
            for j in range(8 - i):
                faces.append((points[i, j], points[i + 1, j], points[i, j + 1]))
                shades.append(shade)
                if i + j < 7:
                    faces.append(
                        (points[i + 1, j], points[i + 1, j + 1], points[i, j + 1])
                    )
                    shades.append(shade)

    outer = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i, edge in enumerate(outer):
        nxt = outer[(i + 1) % 4]

        def between(a, b, u):
            return tuple(x + (y - x) * u for x, y in zip(a, b))

        a = between(edge, nxt, 0.09)
        b = between(nxt, edge, 0.09)
        mid = between((0.5, 0.5), between(edge, nxt, 0.5), 0.18)
        triangle(a, b, mid, i % 2)
        triangle(edge, a, (0.5, 0.5), 2)
        triangle(b, nxt, (0.5, 0.5), 2)
        triangle(a, mid, (0.5, 0.5), 2)
        triangle(mid, b, (0.5, 0.5), 2)
    obj = sheet("Jamaica • cloth", verts, faces, [GREEN, BLACK, SUN], shades)
    for q in obj.data.polygons:
        q.use_smooth = True
    box(x, y, z - 0.43 * w, 0.057 * w, 0.057 * w, w * 1.48, "654130", 0.03)
    orb(x, y, z + 0.32 * w, 0.113 * w, 0.113 * w, 0.113 * w, SUN)
    return obj


def leaf(origin, angle, length, width, up, fall, hue, split=False):
    a = Vector((cos(angle), sin(angle), 0))
    b = Vector((-sin(angle), cos(angle), 0))
    vs = []
    fs = []
    ids = []
    sections = 26 if split else 10
    for i in range(sections + 1):
        u = i / sections
        mid = (
            Vector(origin)
            + a * length * u
            + Vector((0, 0, length * (up * u - fall * u * u)))
        )
        span = width * (0.013 + sin(pi * u) ** 0.67)
        for side in (-1, 0, 1):
            t = 0.23 if split and i > 3 and (i + side) % 5 == 0 else 1
            q = mid + b * (span * side * t) + a * abs(side) * span * t * 0.42
            q.z -= abs(side) * span * t * 0.37
            vs.append(tuple(q))
        if i:
            for j in (0, 1):
                k = 3 * (i - 1) + j
                fs.append([k, k + 3, k + 4, k + 1])
                ids.append(j)
    o = sheet(
        "Split palm" if split else "Bromeliad",
        vs,
        fs,
        [LEAVES[hue % 5], LEAVES[(hue + 1) % 5]],
        ids,
    )
    for poly in o.data.polygons:
        poly.use_smooth = True


def palm(x, y, h, lean):
    pts = [
        (x + lean * (i / 8) ** 2, y + 0.24 * sin(i * pi / 8), h * i / 8)
        for i in range(9)
    ]
    stroke("Palm • trunk", None, pts, 0.238, "995332")
    for i in range(1, 17):
        u = i / 17
        band = orb(
            x + lean * u * u,
            y + 0.24 * sin(pi * u),
            h * u,
            0.517,
            0.518,
            0.165,
            "bd7643",
        )
        band.rotation_euler.y = lean * u * 2 / h
    top = pts[-1]
    for i in range(14):
        leaf(
            top,
            2.4 * i,
            h * (0.341 + 0.066 * cos(i)),
            h * 0.056,
            1.04 + 0.46 * sin(i * 3.83),
            1.3,
            i % 4,
            True,
        )
    for i in range(5):
        orb(
            top[0] + 0.237 * sin(i * 2),
            y + 0.24 * cos(i * 2),
            h - 0.23,
            0.48,
            0.48,
            0.63,
            "85b53c",
        )


def plant(x, y, z=0.01, size=1):
    for i in range(10):
        leaf(
            (x, y, z),
            i * 2.39,
            size * (0.665 + 0.22 * cos(i)),
            0.173 * size,
            2.74 + 0.75 * sin(i * 1.74),
            1.48,
            i,
        )
    for k in range(3):
        a = x + 0.35 * size * cos(k * 2.15)
        b = y - 0.35 * size + 0.1 * k
        c = z + size * (1.02 + 0.26 * sin(k * 2))
        for i in range(5):
            q = orb(
                a + 0.118 * size * sin(i * tau / 5),
                b,
                c + 0.118 * size * cos(i * tau / 5),
                0.18 * size,
                0.117 * size,
                0.265 * size,
                ["fe5049", "fd4f87", "ff951c"][k],
            )
            q.rotation_euler.y = i * tau / 5
        orb(a, b - 0.072 * size, c, 0.14 * size, 0.088 * size, 0.14 * size, SUN)


def veranda(x, z, w):
    box(x, 4.52, z, w, 1.87, 0.217, CREAM, 0.08)
    for j in [-1, 1]:
        a = x + j * (w / 2 - 0.133)
        box(a, 3.71, z + 1.538, 0.151, 0.174, 3.09, WHITE)
        for h in (0.2, 2.8):
            box(a, 3.71, z + h, 0.28, 0.284, 0.21, "ffbd4b")
        box(a - 0.26 * j, 3.71, z + 2.691, 0.12, 0.143, 1, WHITE, rot=(0, j * 0.785, 0))
    box(x, 4.49, z + 3.156, w + 0.15, 2.04, 0.222, "bc3b30")
    box(x, 3.45, z + 3.039, w + 0.17, 0.164, 0.19, CREAM)
    for j in range(10):
        a = x + (j - 4.5) * (w - 0.31) / 10
        box(a, 3.668, z + 0.62, 0.079, 0.084, 1.09, WHITE)
    box(x, 3.67, z + 1.14, w, 0.174, 0.165, WHITE)
    for j in [-1, 1]:
        box(x + j * w * 0.287, 3.46, z + 0.587, 1.07, 0.412, 0.427, "bd5340")
        plant(x + j * w * 0.287, 3.466, z + 0.803, 0.48)


def district():
    sc = bpy.context.scene
    # Keep road edges and lot coordinates. Only the wall colour changes.
    for i, c in [(96, "ff996e"), (186, "ffca54"), (252, "ff997f")]:
        paint(sc.objects["Block.%03d" % i], c)
    for x, z, w in [(4.35, 6.51, 6.09), (19.5, 7.44, 6.3), (47, 7.45, 5.08)]:
        veranda(x, z, w)
    for x, y, z, w in [
        (-7.38, 3.54, 8.35, 2.93),
        (1.72, 3.25, 8.14, 2.57),
        (-20.6, 3.65, 8.26, 3.15),
        (16.96, 3.27, 8.94, 3.14),
    ]:
        flag(x, y, z, w)
    for x, y, h, lean in [
        (-14.97, 1.5, 12.7, -0.66),
        (-10.49, 0.51, 10.15, -1.47),
        (0.01, 3.74, 11.07, -0.32),
        (8.64, 0.49, 9.52, 1.19),
        (15.54, 1.67, 13.2, -1.06),
        (-24, 2.63, 9.9, 0.8),
        (-12.84, -13.7, 10, -1.47),
        (11.37, -14.53, 13, 1.33),
        (25, 1.4, 11, -1),
    ]:
        palm(x, y, h, lean)
    for x in [-22.84, -15.86, -11.7, -0.24, 7.62, 16.3, 24.3]:
        box(x, 3.43, 0.43, 1.79, 1.38, 0.86, "b95334", 0.135)
        box(x, 3.43, 0.79, 1.88, 1.42, 0.19, CREAM, 0.06)
        plant(x, 3.36, 0.865, 1.04)
    for x in [-10.73, 7.48, 15.92, -16.13]:
        plant(x, 1.08, 0.015, 1.03)
    # Behind the existing skyline, layered ridges end well beyond the last lot.
    for k in range(2):
        vs = []
        fs = []
        for i in range(97):
            x = -144 + i * 3
            z = (
                28
                + 10 * k
                + 6 * sin(x * 0.103 + k * 4)
                + 3.6 * cos(0.27 * x)
                + 1.55 * sin(x * 0.56)
                + 2 * cos(x * 2)
            )
            vs.extend([(x, 47 + k * 21, -2), (x, 55 + k * 21, z)])
            if i:
                fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
        sheet(
            "Blue Mountains", vs, fs, ["60a79f" if k == 0 else "87b7c8"], [0] * len(fs)
        )
    for a, b, y, z in [
        (-8.7, 0.1, 2.47, 9.63),
        (0.1, 8.56, 2.32, 9.94),
        (-8.7, 8.66, -3.18, 13.08),
    ]:

        def line(t):
            return (a + (b - a) * t, y, z - 1.22 * sin(t * pi))

        stroke("Market line", None, [line(i / 12) for i in range(13)], 0.024, "443032")
        for i in range(round(b - a)):
            x, yy, zz = line((i + 0.5) / round(b - a))
            sheet(
                "Pennant",
                [(x - 0.309, yy, zz), (x, yy + 0.065, zz - 0.828), (x + 0.309, yy, zz)],
                [(0, 1, 2)],
                [(GREEN, SUN, "11182a", "f95249")[i % 4]],
                [0],
            )
    sun = next(o.data for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.angle = 0.101
    sun.color = (1, 0.937, 0.825)


def fruit(x, y, z, seed):
    c = ("ff8031", "ffbc17", "e64c25", "8aba25")[seed % 4]
    mango = orb(x, y, z, 0.356, 0.307, 0.435, c)
    mango.rotation_euler.y = sin(seed * 3.27) * 0.62
    orb(x + 0.069, y, z + 0.201, 0.169, 0.069, 0.061, "538d36").rotation_euler.y = -0.48


def stand(x, y):
    # Painted pushcart with wooden slats and a hand-striped canopy.
    box(x, y, 1.45, 5.18, 1.64, 1.93, TEAL, 0.11)
    for i in range(12):
        box(
            x + (i - 5.5) * 0.417, y - 0.849, 1.54, 0.397, 0.115, 1.743, "11aca0", 0.045
        )
    for j in [-1, 1]:
        a = x + 2.334 * j
        orb(a, y - 0.81, 0.585, 1.15, 0.42, 1.15, INKBLUE)
        orb(a, y - 1.026, 0.585, 0.76, 0.121, 0.76, WHITE)
        orb(a, y - 1.106, 0.585, 0.347, 0.099, 0.347, GOLD)
        box(a, y + 0.614, 4.345, 0.133, 0.154, 4.287, WOOD)
    box(x, y, 2.402, 5.54, 1.96, 0.21, CREAM, 0.082)
    box(x, y - 0.971, 1.58, 3.897, 0.153, 1.09, "074e53", 0.078)
    sign("ISLAND GRILL", x, y - 1.058, 1.58, 0.449, SUN)
    for i in range(11):
        a = x + (i - 5) * 0.539
        c = MELON if i % 2 else "fff0b0"
        box(a, y + 0.06, 6.478, 0.53, 2.54, 0.182, c, 0.077, rot=(0.16, 0, 0))
        box(a, y - 1.171, 6.104, 0.53, 0.17, 0.48, c, 0.079)
        orb(a, y - 1.171, 5.907, 0.528, 0.18, 0.404, c)
    box(x, y, 6.988, 3.733, 0.399, 1.06, "043854", 0.102)
    sign("PATTIES", x, y - 0.212, 6.989, 0.622, SUN)
    for i in range(3):
        bottle(x + 1.242 + 0.433 * i, y, 2.511, (RED, SUN, GREEN)[i])
    for i in range(4):
        box(x - 0.309, y, 2.55 + 0.088 * i, 1.492, 1.06, 0.083, WHITE)
    for i in range(3):
        orb(x - 0.319 + 0.053 * i, y, 2.967 + 0.171 * i, 1.12, 0.747, 0.19, "ffad15")
    for i in range(3):
        for j in range(2):
            fruit(x - 2.22 + 0.409 * i, y - 0.425 + 0.364 * j, 2.729, i + j)
    flag(x - 2.54, y - 0.51, 5.13, 1.74)


def crate(x, y):
    for h in (0.06, 1.132):
        box(x, y, h, 2.681, 1.82, 0.122, WOOD)
        for i in range(4):
            box(x, y - 0.902, h + 0.179 + i * 0.252, 2.64, 0.13, 0.216, "cf7640")
        for j in [-1, 1]:
            box(x + j * 1.252, y, h + 0.558, 0.109, 1.831, 1.045, "aa582d")
    box(x, y, 2.241, 2.797, 1.92, 0.17, "f3aa4d", 0.059)
    box(x, y - 1.003, 1.661, 1.98, 0.067, 0.65, CREAM)
    sign("MANGOES", x, y - 1.051, 1.66, 0.301, TEAL)
    for j in [-1, 1]:
        for i in range(3):
            fruit(x + 1.126 * j, y + 0.57 - 0.46 * i, 2.543, i + int(j + 1))
