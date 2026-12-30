"""Camera paths and camera-only type. Positions use portrait safe-area units."""

from math import sin, cos, pi, exp
import bpy
from mathutils import Vector
from action import key, MURMUR
from motion import curve, ease
from story import captions, counter
from cast import add, sc, rgb

LENS = 26
H = 36 / LENS
W = H * 9 / 16
CAM = sc.camera
CAM.data.lens = LENS
CAM.data.shift_x = CAM.data.shift_y = 0
CAM.data.dof.use_dof = False


def shot(f, impact, walker):
    def move(lo, hi, first, last):
        return Vector(first).lerp(Vector(last), ease((f - lo) / (hi - lo)))

    if f < 39:
        p = move(1, 39, (1.48, -14.9, 4.12), (2.14, -13.6, 3.54))
        aim = move(1, 39, (0, -3.6, 3.53), (-0.28, -3.56, 3.84))
    elif f < 78:
        p = move(39, 77, (2.27, -7.95, 4.0), (1.38, -7.45, 3.61))
        aim = move(39, 77, (-2.01, -3.7, 3.94), (-1.83, -3.85, 4.17))
    elif f < 87:
        p = move(78, 86, (-1.31, -7.3, 4.51), (-1.09, -7.02, 4.29))
        aim = Vector((2.02, -3.67, 4.13))
    elif f < 110:
        p = move(87, 109, (2.17, -7.1, 4.4), (1.20, -6.75, 4.08))
        aim = Vector((-1.73, -3.85, 4.25))
    elif f < 151:
        p = move(110, 145, (-1.75, -14.45, 4.36), (-3.52, -17.35, 6.73))
        aim = move(110, 127, (-0.84, -3.54, 3.08), (-3.67, -3.5, 2.38))
    elif f < 241:
        p = move(151, 236, (-4.2, -16.9, 7.3), (2.8, -27.1, 26.8))
        aim = move(151, 238, (-3.67, -3.3, 2.4), (0, 3.9, 5.04))
    elif f < 266 or 283 <= f < 313:
        p = move(241, 312, (3.54, -4.88, 3.0), (6.09, -3.8, 3.84))
        aim = Vector((6.19, 0.99, 4.01))
    elif f < 283:
        p = move(266, 282, (0.48, -3.58, 4.62), (1.14, -2.95, 4.05))
        aim = Vector((0.29, 1.52, 4.07))
    elif f < 331:
        p = walker + move(313, 330, (4.56, -4.32, 4.06), (3.86, -3.9, 3.66))
        aim = walker + Vector((0.15, 0, 4))
    elif f < 376:
        p = move(331, 375, (-1.3, -15.4, 11.02), (-5.84, -4.16, 4.08))
        aim = move(331, 375, (-4.68, -1.36, 2.64), (-4.65, 0.12, 4.19))
    else:
        p = move(376, 450, (-5.21, -4.19, 3.89), (-4.63, -2.53, 4.64))
        aim = move(376, 450, (-4.67, 0.11, 4.38), (-4.68, -0.08, 4.61))
    dt = f - impact
    if 0 <= dt <= 10:
        p += Vector((0.142 * cos(dt * 2.7), 0, -0.224 * sin(dt * 2.14 + 0.6))) * exp(
            -dt / 3.3
        )
    q = (aim - p).to_track_quat("-Z", "Y")
    key(CAM, "location", f, p)
    key(CAM, "rotation_euler", f, q.to_euler())

    def project(world):
        x, y, z = q.inverted() @ (world - p)
        if z >= -0.1:
            return (-1, -1)
        return (0.5 - x / (z * W), 0.5 - y / (z * H))

    return project


def ink(label, col):
    m = bpy.data.materials.new(label)
    m.use_nodes = True
    m.diffuse_color = rgb(col)
    nt = m.node_tree
    nt.nodes.clear()
    text = nt.nodes.new("ShaderNodeEmission")
    text.inputs[0].default_value = rgb(col)
    if col == "ff0000":
        text.inputs[1].default_value = 3.0
    nt.links.new(text.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return m


INK = {
    color: ink(color, color)
    for color in ("100f19", "ffffff", "ffdc22", "ff292b", "ff0000", "81fff1")
}
labels = {}


def label(text, color, highlight=None):
    token = (text, color, highlight)
    if token in labels:
        return labels[token]
    anchor = add("Title " + text, None, CAM, (0, 0, 1))
    for outline in [True, False]:
        font = bpy.data.curves.new("Type", "FONT")
        font.body = text
        font.align_x = "CENTER"
        font.align_y = "CENTER"
        font.font = bpy.data.fonts["Poppins Bold"]
        font.resolution_u = 8
        font.materials.append(INK["100f19" if outline else color])
        if outline:
            font.offset = 0.039
        elif highlight:
            font.materials.append(INK["ffdc22"])
            for i in range(*highlight):
                font.body_format[i].material_index = 1
        o = add(
            "Edge" if outline else "Letters",
            font,
            anchor,
            (0, 0, -0.002 if outline else 0),
        )
        o.visible_shadow = o.visible_glossy = o.visible_diffuse = (
            o.visible_transmission
        ) = o.visible_volume_scatter = False
    labels[token] = anchor
    return anchor


def prepare(plan):
    spans = {}
    for start, stop, words, active in captions(plan):
        text = " ".join(words).upper()
        offset = sum(len(w) + 1 for w in words[:active])
        anchor = label(text, "ffffff", (offset, offset + len(words[active])))
        for f in range(start, stop):
            spans[f] = (anchor, start)
    return spans


def counters(f, plan, positions):
    # Leading labels track the face horizontally. Hero and speaker stay red.
    if f <= 150 and not 78 <= f < 87:
        value, pop = counter(f, 9, plan["meme"])
        if f <= plan["meme"][-1] + 4 and value == 0:
            pop *= 1.13
        color = "ff0000" if value == 0 and f < plan["meme"][-1] + 5 else "ff292b"
        yield (
            "Crowd",
            f"{value} WORD{'S' if value != 1 else ''} LEFT",
            color,
            0.62,
            0.845,
            pop,
        )
    if 151 <= f <= 240:
        for actor, number in (
            ("Eli", 100),
            ("Kai", 64239),
            ("Bea", 309811),
            ("Prince", 8472199),
            ("Rue", 40133),
            ("Jay", 335699),
        ):
            if actor == "Eli":
                continue
            val, pop = counter(f, number, MURMUR.get(actor, []))
            x, y = positions[actor]
            if 0.055 < x < 0.945 and 0.22 < y < 0.83:
                yield actor, f"{val:,}", "81fff1", 0.212, min(0.91, y + 0.094), pop
    if 241 <= f < 331:
        actor = "Prince" if f < 266 or 283 <= f < 313 else ("Bea" if f < 283 else "Jay")
        start = {"Prince": 8472199, "Bea": 309811, "Jay": 335699}[actor]
        val, pop = counter(f, start, MURMUR[actor])
        yield (
            actor,
            f"{val:,} WORDS LEFT",
            "ffdc22" if actor == "Prince" else "81fff1",
            0.84,
            0.85,
            pop,
        )
    if f >= plan["reveal"]:
        yield (
            "Eli",
            "100 WORDS LEFT",
            "ff292b",
            0.76,
            0.866,
            1
            + 0.145 * exp(-(f - plan["reveal"]) / 6) * cos((f - plan["reveal"]) * 0.75),
        )


def layout(plan, positions):
    spans = prepare(plan)
    overlay = {}
    for f, pts in positions.items():
        overlay[f] = [
            (n, label(t, c), width, y, pop)
            for n, t, c, width, y, pop in counters(f, plan, pts)
        ]
    bpy.context.view_layer.update()
    widths = {
        anchor: max(
            0.1,
            max(v[0] for v in anchor.children[0].bound_box)
            - min(v[0] for v in anchor.children[0].bound_box),
        )
        for anchor in labels.values()
    }
    prev = set()
    for f, items in overlay.items():
        active = set()
        used = []

        def place(a, x, y, width, pop, cap):
            size = min(width / widths[a], cap) * pop
            half = widths[a] * size / 2
            x = min(1 - 0.036 - half, max(0.036 + half, x))
            key(a, "location", f, ((x - 0.5) * W, (y - 0.5) * H, -1))
            key(a, "scale", f, (size * W,) * 3)
            active.add(a)

        if f in spans:
            a, start = spans[f]
            place(a, 0.5, 0.173, 0.84, 1 + 0.055 * exp(-(f - start) * 0.83), 0.105)
        for name, a, width, y, pop in items:
            x = positions[f][name][0]
            if 151 <= f <= 240:
                x = min(0.84, max(0.16, x))
                while y < 0.93 and (
                    any(abs(x - u) < 0.25 and abs(y - v) < 0.06 for u, v in used)
                    or any(
                        abs(x - u) < 0.14 and abs(y - v) < 0.056
                        for u, v in positions[f].values()
                    )
                ):
                    y += 0.061
                if y >= 0.93:
                    continue
                used.append((x, y))
            place(a, x, y, width, pop, 0.094)
        for a in prev - active:
            key(a, "location", f, (0, 0, 1))
        prev = active
    # Hold the last state before a cut. Never interpolate a hidden title through the lens.
    for a in labels.values():
        from action import channels

        changes = channels.get((a, "location"))
        if changes and changes[0][0] > 1:
            changes.insert(0, (1, (0, 0, 1)))
