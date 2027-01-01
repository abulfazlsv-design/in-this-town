"""Sunny Buns kitchen, food and wardrobe. All props in rig units."""

import bpy
from math import sin, cos, pi, sqrt
import actors, camera
from cast import add, paint
from world import box, orb, sign, WHITE, INKBLUE, RED, GOLD, AQUA

X = 110
CHERRY, PETROL, CREAM, METAL = "c22437", "124552", "ffdf9a", "b3d2d7"
BUN, BREAD, MEAT, GREENS = "ea8125", "ffbd57", "702917", "77cc39"
ROLES = {
    "Boss": ("193a49", "572c1c", "plain"),
    "New": ("f5ae31", "ac4a20", "plain"),
    "Kai": ("f7748e", "351f34", "buns"),
    "Rue": ("765bd7", "231e32", "sport"),
    "Crowd": ("159994", "261e30", "cap"),
    "Eli": ("da2938", None, "plain"),
}


def cast():
    team = actors.ensemble(ROLES)
    for n, label in [
        ("Eli", "ELI"),
        ("Boss", "BOSS"),
        ("Crowd", "MAX"),
        ("New", "NEW"),
    ]:
        a = team[n]
        body = a["Torso"]
        # The shirt and sleeve materials come from the V4 fabric shader.
        for child in body.children:
            if "Block" in child.name:
                child.hide_render = child.hide_viewport = True
        for side in ["L", "R"]:
            for child in a["Shoulder." + side].children:
                if "Block" in child.name:
                    paint(child, GOLD)
        apron = PETROL if n != "Boss" else "212132"
        box(0, -0.52, 0.74, 1.79, 0.124, 1.53, apron, 0.059, p=body)
        for j in [-1, 1]:
            box(
                0.59 * j,
                -0.543,
                1.66,
                0.15,
                0.09,
                0.57,
                apron,
                0.036,
                p=body,
                rot=(0, -0.24 * j, 0),
            )
            orb(0.59 * j, -0.612, 1.41, 0.095, 0.052, 0.095, GOLD, body)
        box(0, -0.596, 0.58, 1.11, 0.056, 0.48, "31626b", 0.024, p=body)
        box(0, -0.635, 0.78, 1.12, 0.025, 0.048, GOLD, p=body)
        box(0.23, -0.619, 1.176, 0.71, 0.065, 0.285, WHITE, 0.032, p=body)
        sign(label, 0.23, -0.657, 1.174, 0.191, INKBLUE, body)
        if n == "Boss":
            for j in [-1, 1]:
                box(
                    j * 0.198,
                    -0.58,
                    1.72,
                    0.35,
                    0.17,
                    0.22,
                    RED,
                    0.054,
                    p=body,
                    rot=(0, 0.26 * j, 0),
                )
                box(
                    j * 0.203,
                    -0.743,
                    0.475,
                    0.41,
                    0.09,
                    0.091,
                    "512d27",
                    0.052,
                    p=a["Head"],
                    rot=(0, 0.26 * j, 0),
                )
            orb(0, -0.68, 1.73, 0.19, 0.09, 0.16, GOLD, body)
        if n == "New":
            box(0, 0.01, 1.66, 1.6, 1.47, 0.61, WHITE, 0.21, p=a["Head"])
            box(0, 0.01, 1.49, 1.62, 1.49, 0.136, CHERRY, 0.065, p=a["Head"])
            sign("SB", 0, -0.74, 1.74, 0.22, CHERRY, a["Head"])
    return team


def bottle(x, y, z, c):
    box(x, y, z + 0.38, 0.38, 0.38, 0.76, c, 0.15)
    box(x, y, z + 0.81, 0.26, 0.26, 0.16, WHITE, 0.06)
    box(x, y, z + 0.98, 0.087, 0.087, 0.21, c, 0.039)
    box(x, y - 0.19, z + 0.38, 0.239, 0.026, 0.26, CREAM, 0.012)


def diner():
    # Open service side to preserve the V4 sun and sky.
    box(X, 1, -0.13, 32, 25, 0.27, "eab77e")
    box(X, 5.25, 4.52, 31, 0.38, 9.04, "e0a25e")
    # Extend the diner up to a clerestory. Avoid a floating wall silhouette in the wide shots.
    box(X, 5.25, 12.58, 31, 0.38, 7.1, "ffe2a2")
    box(X, 5, 8.48, 31, 0.17, 0.34, CHERRY)
    for i in range(-5, 6):
        x = X + i * 2.7
        box(x, 4.76, 10.48, 2.52, 0.27, 2.96, WHITE)
        box(x, 4.58, 10.48, 2.24, 0.15, 2.66, "7fd8f4")
        box(x, 4.47, 10.48, 0.083, 0.09, 2.69, WHITE)
    for j in range(5):
        for i in range(-15, 16):
            box(
                X + i + 0.5 * (j % 2),
                5.034,
                0.39 + j * 0.74,
                0.97,
                0.114,
                0.71,
                ("fae6b9", "ffedc9", "ffe4bb")[(i + 2 * j) % 3],
                0.043,
            )
    box(X, 4.96, 3.8, 31, 0.26, 0.24, CHERRY)
    box(X, 4.966, 5.86, 31, 0.237, 3.86, "209d9d")
    for i in range(-19, 20):
        box(X + i * 0.8, 4.82, 5.86, 0.074, 0.12, 3.86, "147c85")
    for i in range(-9, 10):
        box(
            X + 1.57 * i,
            4.46,
            7.83,
            1.565,
            1.5,
            0.4,
            CHERRY if i % 2 else WHITE,
            0.14,
            rot=(0.18, 0, 0),
        )
    box(X, 4.67, 6.97, 7.5, 0.29, 1.04, CHERRY, 0.14)
    sign("SUNNY  BUNS", X, 4.505, 6.97, 0.94)
    # Backlit menu strips, ring-bound calendar and employee plaque.
    for j in [-1, 1]:
        a = X + 6.01 * j
        box(a, 4.59, 5.54, 4.39, 0.33, 2.95, CREAM, 0.105)
        box(a, 4.39, 5.54, 4.13, 0.14, 2.7, PETROL, 0.069)
        sign("COMBOS" if j < 0 else "SIDES", a, 4.3, 6.42, 0.51, GOLD)
        for i, words in enumerate(
            (
                ["SUNNY MELT     6", "DOUBLE            8", "MINI BUN          4"]
                if j < 0
                else ["FRIES           3", "SUNDAE      4", "SHAKE        5"]
            )
        ):
            sign(words, a, 4.297, 5.86 - 0.551 * i, 0.34)
        for i in [-1, 1]:
            box(a + 0.32 * i, 3.2, 1.39, 0.57, 1.81, 2.79, METAL)
        box(a, 3.23, 2.88, 4.68, 1.99, 0.19, INKBLUE)
        for i in range(5):
            box(a - 1.6 + i * 0.8, 3.14, 3.01, 0.71, 1.33, 0.115, "58717a")
        for i in [-1, 1]:
            box(a + i * 1.52, 2.21, 2.52, 0.47, 0.12, 0.19, "ff6c30")
        box(a, 2.29, 1.45, 3.71, 0.12, 1.29, "31424a")
        box(a, 2.12, 2.03, 3.49, 0.21, 0.132, METAL, 0.06)
    for j in [-1, 1]:
        a = X + 2.28 * j
        box(a, 4.61, 5.22, 2.37, 0.17, 2.11, CHERRY if j > 0 else GOLD, 0.085)
        box(a, 4.489, 5.12, 2.21, 0.11, 1.7, WHITE if j > 0 else INKBLUE)
        if j > 0:
            for i in [-1, 1]:
                box(a + i * 0.66, 4.445, 6.24, 0.099, 0.16, 0.34, INKBLUE)
            sign("MONDAY", a, 4.41, 5.63, 0.466, CHERRY)
            sign("-1", a, 4.41, 5.1, 0.81, INKBLUE)
            sign("RANDOM MEMORY", a, 4.41, 4.57, 0.196, CHERRY)
        else:
            sign("ELI", a, 4.41, 5.55, 0.61, GOLD)
            for i in range(3):
                orb(a + (i - 1) * 0.43, 4.396, 5.1, 0.275, 0.08, 0.275, GOLD)
            sign("3 YEARS", a, 4.41, 4.63, 0.38)
    box(X, 3.68, 1.39, 7.18, 1.98, 2.76, "f87b48")
    box(X, 3.65, 2.85, 7.32, 2.16, 0.19, WHITE)
    for i in range(-3, 4):
        box(X + 0.976 * i, 2.65, 1.48, 0.91, 0.11, 2.34, CHERRY)
        box(X + 0.976 * i, 2.54, 2.19, 0.47, 0.127, 0.083, METAL)
    for j in [-1, 1]:
        for i, c in enumerate([RED, GOLD, "f6fcf8"]):
            bottle(X + j * (1.73 + i * 0.52), 3.22, 2.95, c)
        for i in range(4):
            box(X + j * 0.87, 3.34, 3.02 + i * 0.13, 1.18, 1.01, 0.126, WHITE, 0.058)
    # Red diner counter with a narrow checker stripe, stainless rim and boards.
    box(X, -2.23, 1.09, 26, 1.96, 2.16, CHERRY, 0.096)
    box(X, -2.23, 2.265, 26.24, 2.21, 0.19, WHITE, 0.083)
    box(X, -3.22, 1.87, 26, 0.055, 0.49, CREAM)
    for i in range(-51, 52):
        box(
            X + i * 0.25,
            -3.266,
            1.87 + (-1) ** i * 0.12,
            0.25,
            0.031,
            0.24,
            INKBLUE,
            0.008,
        )
    for x in [X - 0.48, X + 4.42]:
        box(x, -1.92, 2.42, 2.14, 1.7, 0.12, "b65425", 0.057)
        box(x, -1.92, 2.49, 2.1, 1.66, 0.04, "ffbe68", 0.018)
    for x in [X - 3.32, X + 1.93, X + 6.47]:
        for i, c in enumerate([RED, GOLD]):
            bottle(x + i * 0.55, -2.74, 2.36, c)
        box(x + 0.27, -2.74, 2.46, 1.13, 0.61, 0.2, METAL)
    for j in [-1, 1]:
        a = X + j * 10
        box(a, 4.58, 4.12, 2.54, 0.6, 6.3, CHERRY, 0.12)
        sign("FIZZ", a, 4.24, 6.59, 0.66)
        box(a, 4.23, 3.81, 2.31, 0.14, 4.54, PETROL)
        for i in range(4):
            for k, c in enumerate([RED, GOLD, AQUA]):
                box(a + (k - 1) * 0.61, 4.01, 2.4 + i, 0.46, 0.39, 0.78, c, 0.16)
        box(a, 3.73, 7.71, 0.085, 0.1, 3, INKBLUE)
        orb(a, 3.73, 6.42, 1.55, 1.55, 0.91, GOLD)


def layer(kind):
    p = add("Food " + kind, None, None, (0, 0, -70))
    if kind == "base":
        box(0, 0, 0.108, 1.48, 1.32, 0.216, BREAD, 0.105, p=p)
        for i in range(9):
            a = i * pi * 2 / 9
            orb(0.62 * cos(a), 0.55 * sin(a), 0.25, 0.44, 0.38, 0.15, GREENS, p)
        box(0, 0, 0.256, 1.33, 1.24, 0.121, "499828", 0.06, p=p)
    elif kind == "patty":
        box(0, 0, 0.135, 1.515, 1.339, 0.27, MEAT, 0.129, p=p)
        box(0, 0, 0.296, 1.46, 1.34, 0.062, "ffbf19", 0.027, p=p, rot=(0, 0, 0.2))
        box(
            0.34,
            -0.67,
            0.218,
            0.36,
            0.069,
            0.195,
            "ffbf19",
            0.034,
            p=p,
            rot=(-0.22, 0.09, 0.0),
        )
        for j in [-1, 1]:
            orb(j * 0.36, 0, 0.378, 0.815, 1.33, 0.129, "ee3024", p)
    elif kind == "lid":
        box(0, 0, 0.099, 1.51, 1.345, 0.199, BUN, 0.09, p=p)
        orb(0, 0, 0.142, 1.55, 1.41, 0.559, BUN, p)
        for k in range(19):
            a = k * 2.4
            r = 0.66 * sqrt((k + 0.24) / 19)
            egg = orb(
                r * cos(a),
                0.91 * r * sin(a),
                0.144 + 0.279 * sqrt(1 - (r / 0.775) ** 2),
                0.118,
                0.046,
                0.039,
                CREAM,
                p,
            )
            egg.rotation_euler.z = 2 * a
    return p


def flames():
    flames = []
    for i in range(9):
        col = ["ff4806", "ff9c07", "fff33c"][0 if i < 5 else (1 if i < 8 else 2)]
        flame = orb(0, 0, 0, 0.47, 0.39, 1, col, name="Flame")
        # Taper and bend the tips. Use a unique mesh for each flame.
        flame.data = flame.data.copy()
        for v in flame.data.vertices:
            z = v.co.z + 0.5
            v.co.x = v.co.x * (1.16 - z) + 0.095 * z * z
            v.co.y *= 1.2 - z
            v.co.z = z
        m = camera.ink("Fire", col)
        m.node_tree.nodes.get("Emission").inputs[1].default_value = 1.5
        flame.data.materials[0] = m
        flames.append(flame)
    return flames
