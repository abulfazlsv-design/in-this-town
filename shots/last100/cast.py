"""Non-destructive V4 wardrobe and casting for street stories."""

import bpy, bmesh
from mathutils import Vector
from math import pi
import eli

sc = bpy.context.scene
objects = sc.objects
BASE_SHADER = objects["Shirt"].active_material
mats = {}


def rgb(hexstr):
    return tuple((int(hexstr[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)


def fabric(color):
    if color not in mats:
        m = BASE_SHADER.copy()
        m.name = "Wardrobe " + color
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = rgb(color)
        m.diffuse_color = rgb(color)
        if color == "ffbc38":
            bs.inputs["Metallic"].default_value = 0.68
            bs.inputs["Roughness"].default_value = 0.21
        mats[color] = m
    return mats[color]


def paint(o, col):
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = fabric(col)


def add(name, data, parent, pos):
    o = bpy.data.objects.new(name, data)
    sc.collection.objects.link(o)
    o.parent = parent
    o.location = pos
    return o


shapes = {}


def shape(name, parent, pos, dims, col, rounding=0.05, rot=(0, 0, 0)):
    key = (tuple(dims), rounding, col)
    if key not in shapes:
        b = bmesh.new()
        if rounding is None:
            bmesh.ops.create_uvsphere(b, u_segments=20, v_segments=12, radius=0.5)
        else:
            bmesh.ops.create_cube(b, size=1)
        for v in b.verts:
            for k, d in enumerate(dims):
                v.co[k] *= d
        if rounding:
            bmesh.ops.bevel(
                b,
                geom=list(b.edges),
                offset=min(min(dims) * 0.49, rounding),
                segments=4,
                affect="EDGES",
            )
        mesh = bpy.data.meshes.new(name)
        b.to_mesh(mesh)
        b.free()
        for p in mesh.polygons:
            p.use_smooth = (
                rounding is None
                or len(p.vertices) != 4
                or max(map(abs, p.normal)) < 0.99999
            )
        mesh.materials.append(fabric(col))
        shapes[key] = mesh
    o = add(name, shapes[key], parent, pos)
    o.rotation_euler = rot
    return o


def clone(name):
    src = objects["Crowd"]
    links = {o: o.copy() for o in [src, *src.children_recursive]}
    for original, o in links.items():
        o.name = (
            name + original.name[5:]
            if original.name.startswith("Crowd")
            else name + "." + original.name
        )
        o.parent = links.get(original.parent)
        o.matrix_parent_inverse = original.matrix_parent_inverse.copy()
        sc.collection.objects.link(o)
    return links


def actor(name, color, hair, look):
    if name not in eli.CAST:
        clone(name)
    root = objects[name]
    parts = {k: objects[name + "." + k] for k in eli.CONTROLS}
    head = parts["Head"]
    body = parts["Torso"]
    root["costume"] = look

    def prop(label, parent, pos, size, c, bevel=0.05, r=(0, 0, 0)):
        return shape(name + "." + label, parent, pos, size, c, bevel, r)

    for o in body.children:
        if "Shirt" in o.name:
            paint(o, color)
        if ("Star" in o.name or "Ball" in o.name) and look not in ("sport", "runner"):
            o.hide_viewport = o.hide_render = True
    for o in head.children:
        if "Sculpted" in o.name or (
            o.type == "MESH"
            and o.active_material
            and o.active_material.name in ("492719", "623829")
        ):
            if hair:
                paint(o, hair)
    for i, side in enumerate(("R", "L")):
        sign = i * 2 - 1
        arm = parts["Shoulder." + side]
        for o in arm.children:
            if "Arm" not in o.name:
                paint(o, color)
        if look in ("hoodie", "heir", "varsity"):
            # A long sleeve over the rounded arm. The original hand remains exposed.
            prop(
                "Cuff",
                arm,
                (0, 0, -1.27),
                (0.98, 1.01, 0.22),
                "222834" if look == "hoodie" else "fff8e4",
                0.09,
            )
            prop("Sleeve", arm, (0, 0, -0.606), (1.008, 1.035, 1.34), color, 0.18)
        if look == "hoodie":
            for o in parts["Foot." + side].children:
                paint(o, "fafaff")
            for o in parts["Hip." + side].children:
                if o.type == "MESH":
                    o.scale.x *= 1.025
                    o.scale.y *= 1.11
                    m = o.active_material.copy()
                    for n in m.node_tree.nodes:
                        if n.type == "VALTORGB":
                            for stop in n.color_ramp.elements:
                                stop.color = tuple(x * 0.52 for x in stop.color[:3]) + (
                                    1,
                                )
                    o.material_slots[0].link = "OBJECT"
                    o.material_slots[0].material = m
            prop(
                "Drawcord",
                body,
                (sign * 0.18, -0.529, 1.43),
                (0.043, 0.047, 0.60),
                "eeeee9",
                0.019,
                (0, sign * 0.08, 0),
            )
            prop(
                "Tip",
                body,
                (sign * 0.155, -0.531, 1.13),
                (0.057, 0.052, 0.09),
                "9698a5",
            )
        brow = prop(
            "Brow." + side,
            head,
            (sign * 0.224, -0.686, 0.818),
            (0.255, 0.055, 0.052),
            hair or "492719",
            0.024,
        )
        pupil = prop(
            "Pupil." + side,
            head,
            (sign * 0.215, -0.719, 0.64),
            (0.11, 0.065, 0.16),
            "291c25",
            None,
        )
        prop(
            "Glimmer",
            pupil,
            (-0.017, -0.03, 0.024),
            (0.032, 0.016, 0.034),
            "ffffff",
            None,
        )
        parts["b" + side] = brow
        parts["p" + side] = pupil
    if look == "hoodie":
        prop("Hood", body, (0, 0.49, 1.48), (1.93, 0.89, 1.28), color, None)
        prop("Collar", body, (0, 0.03, 1.81), (1.88, 1.38, 0.38), "212330", None)
        prop(
            "Kangaroo pocket",
            body,
            (0, -0.492, 0.47),
            (1.49, 0.125, 0.55),
            "1c1e28",
            0.055,
        )
        for sign in (-1, 1):
            prop(
                "Pocket seam",
                body,
                (sign * 0.626, -0.564, 0.48),
                (0.063, 0.028, 0.38),
                "343845",
                0.012,
                (0, -sign * 0.45, 0),
            )
    if look == "heir":
        prop("Silk", body, (0, -0.506, 1.03), (0.55, 0.05, 1.54), "fff9e2")
        for sign in (-1, 1):
            prop(
                "Lapel",
                body,
                (sign * 0.368, -0.548, 1.31),
                (0.28, 0.071, 1.0),
                "542964",
                0.024,
                (0, sign * 0.38, 0),
            )
            prop(
                "Chain",
                body,
                (sign * 0.21, -0.59, 1.55),
                (0.064, 0.046, 0.68),
                "ffbc38",
                0.02,
                (0, sign * 0.66, 0),
            )
        prop("Medallion", body, (0, -0.615, 1.21), (0.39, 0.075, 0.39), "ffbc38", None)
        prop(
            "Watch",
            parts["Shoulder.R"],
            (0, 0, -1.40),
            (1.015, 1.047, 0.17),
            "ffbc38",
            0.065,
        )
        prop(
            "Pocket square", body, (0.683, -0.544, 1.25), (0.325, 0.04, 0.14), "fff1dd"
        )
    if look in ("cap", "runner"):
        prop("Cap", head, (0, 0.05, 1.49), (1.65, 1.67, 0.76), color, None)
        prop(
            "Bill",
            head,
            (0, -0.74, 1.31),
            (1.49, 0.95, 0.104),
            color,
            0.05,
            (0.09, 0, 0),
        )
        prop("Patch", head, (0, -0.764, 1.535), (0.36, 0.09, 0.24), "ffdf78")
    if look == "varsity":
        prop("Zip", body, (0, -0.528, 1.02), (0.068, 0.056, 1.6), "fffbea")
        for sign in (-1, 1):
            prop(
                "Band", body, (sign * 0.55, -0.505, 0.37), (0.77, 0.054, 0.15), "fffbea"
            )
    if look == "buns":
        for sign in (-1, 1):
            prop("Bun", head, (sign * 0.71, 0.04, 1.39), (0.78, 0.89, 0.77), hair, None)
            prop(
                "Ear ring",
                head,
                (sign * 0.685, -0.34, 0.40),
                (0.10, 0.12, 0.246),
                "ffbc38",
                None,
            )
    parts["root"] = root
    parts["inside"] = [o for o in parts["Mouth"].children if o.type == "MESH"]
    parts["lip"] = next(o for o in parts["Mouth"].children if o.type == "CURVE")
    return parts


def street():
    # Keep the original town in place. Remove the unrelated comment sign only in this shot.
    sign = (
        ["Nice video", "@Eli   6h", "Stroke.006", "Stroke.007"]
        + ["Block.%03d" % i for i in range(22, 28)]
        + ["Ball.%03d" % i for i in range(16, 19)]
    )
    for o in list(objects):
        if (
            o.name in sign
            or o.name.startswith(("Profile", "Sphere"))
            or o.name in ("Block.1668", "Block.1669", "Block.1670")
        ):
            o.hide_render = o.hide_viewport = True
    # Extend the same street behind and beside the wide shot using linked V4 facades.
    base = list(objects)
    for dx, dy in ((-31, 1), (31, 1), (10, 22), (-20, 25), (41, 26)):
        for o in base:
            if o.parent or o.type != "MESH" or o.hide_render:
                continue
            idx = int(o.name.split(".")[-1]) if o.name.startswith("Block.") else -1
            if 28 <= idx <= 475 or 1671 <= idx or o.name.startswith("Gable"):
                c = o.copy()
                c.name = "Street." + o.name
                c.location += Vector((dx, dy, 0))
                sc.collection.objects.link(c)
    shape("District", None, (0, 10, -0.27), (150, 135, 0.33), "91a8a0", 0)
    shape("Avenue", None, (0, -6.2, -0.052), (125, 12, 0.11), "505c73", 0)
    for x in range(-48, 49, 4):
        shape("Lane", None, (x, -6.5, 0.004), (2, 0.135, 0.004), "ffedb9", 0)
    for x in (-10, 10):
        for j in range(10):
            shape(
                "Crosswalk",
                None,
                (x, -11.55 + j * 1.14, 0.004),
                (3.25, 0.62, 0.005),
                "eeeae2",
                0,
            )
    for x in (-18, -8, 9, 16, 24):
        shape("Plane tree", None, (x, 2.4, 1.95), (0.58, 0.58, 4.0), "865033", 0.15)
        for k in range(3):
            shape(
                "Leaves",
                None,
                (x + (k - 1) * 0.84, 2.4, 4.52 + (k == 1) * 0.92),
                (2.55, 2.41, 2.84),
                ("329769", "82c945", "51b555")[k],
                None,
            )
