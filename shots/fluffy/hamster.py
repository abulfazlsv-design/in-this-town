"""Small animal rig in V4 units. Groom stays in local space as the cheeks puff."""

import bpy, bmesh, numpy as np
from cast import add, fabric
from world import orb

CREAM = "fff1cf"
HONEY = "e18b3b"
PINK = "f0847b"
DARK = "44202a"


def stroke(name, p, pts, width, color):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = width
    data.bevel_resolution = 3
    data.resolution_u = 10
    spl = data.splines.new("BEZIER")
    spl.bezier_points.add(len(pts) - 1)
    for i, (pt, co) in enumerate(zip(spl.bezier_points, pts)):
        pt.co = co
        pt.handle_left_type = pt.handle_right_type = "AUTO"
        if name == "Whisker":
            pt.radius = 1.0 - i / (len(pts) - 0.67)
    data.materials.append(fabric(color))
    return add(name, data, p, (0, 0, 0))


def soft(color):
    material = fabric(color).copy()
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.79
    shader.inputs["Sheen Weight"].default_value = 0.26
    return material


def ball(name, parent, pos, r, color):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1)
    for v in bm.verts:
        for i in range(3):
            v.co[i] *= r[i]
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.materials.append(soft(color))
    return add(name, mesh, parent, pos)


def groom(rng, parent, r, color, count, length):
    # Tapered strands comb away from the muzzle, with a shorter pile on the face.
    norm = rng.normal(size=(count, 3))
    norm /= np.linalg.norm(norm, axis=1)[:, None]
    base = norm * np.array(r)
    flow = np.column_stack(
        [norm[:, 0] * 0.37, np.full(count, 0.56), np.full(count, -0.53)]
    )
    flow -= norm * (flow * norm).sum(axis=1)[:, None]
    reach = rng.uniform(0.52, 1.31, (count, 1)) * length
    reach *= np.where(norm[:, 1:2] < -0.72, 0.52, 1.0)
    reach *= np.where(norm[:, 2:3] < -0.8, 0.17, 1.0)
    tip = base + reach * (norm * 0.71 + flow + rng.normal(0, 0.14, (count, 3)))
    pts = np.stack(
        [base - norm * 0.007, base + reach * (norm * 0.51 + flow * 0.29), tip], axis=1
    )
    groom = bpy.data.hair_curves.new("Tapered guard hairs")
    groom.add_curves([3] * count)
    radius = groom.attributes.new("radius", "FLOAT", "POINT")
    radius.data.foreach_set(
        "value", np.tile(np.array([0.0036, 0.0023, 0.00024], dtype="f"), count)
    )
    groom.attributes["position"].data.foreach_set("vector", pts.astype("f").ravel())
    groom.materials.append(soft(color))
    return add("Fur • " + parent.name, groom, parent, (0, 0, 0))


def build():
    rng = np.random.default_rng(411)
    root = add("Hamster", None, None, (0, 0, 0))

    def fluff(name, p, xyz, r, c, n, length):
        shell = ball(name, p, xyz, r, c)
        groom(rng, shell, r, c, n, length)
        return shell

    body = fluff(
        "Haunches", root, (0, 0.21, 0.53), (0.662, 0.715, 0.486), HONEY, 10100, 0.068
    )
    chest = fluff(
        "Bib", root, (0, -0.17, 0.423), (0.526, 0.523, 0.40), CREAM, 3700, 0.048
    )
    head = fluff(
        "Hamster.Head",
        root,
        (0, -0.25, 0.875),
        (0.632, 0.52, 0.515),
        HONEY,
        12700,
        0.062,
    )
    a = dict(
        root=root,
        head=head,
        body=body,
        chest=chest,
        ears=[],
        eyes=[],
        cheeks=[],
        paws=[],
    )
    for j in [-1, 1]:
        ear = fluff(
            "Velvet ear",
            head,
            (j * 0.475, -0.025, 0.366),
            (0.162, 0.099, 0.19),
            "ac5740",
            720,
            0.032,
        )
        ear.rotation_euler = (0.12, j * 0.35, j * 0.22)
        ball("Inner ear", ear, (0, -0.063, 0.01), (0.12, 0.059, 0.14), "ffac9f")
        a["ears"].append(ear)
        cheek = fluff(
            "Cheek pouch",
            head,
            (j * 0.297, -0.323, -0.143),
            (0.363, 0.255, 0.265),
            CREAM,
            4300,
            0.054,
        )
        a["cheeks"].append(cheek)
        eye = ball(
            "Hamster.Eye",
            head,
            (j * 0.302, -0.466, 0.063),
            (0.105, 0.092, 0.127),
            "25131c",
        )
        eye.rotation_euler.z = j * 0.32
        bs = eye.active_material.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Roughness"].default_value = 0.145
        bs.inputs["Sheen Weight"].default_value = 0
        bs.inputs["Coat Weight"].default_value = 0.42
        for x, y, z, d in [
            (-0.024, -0.081, 0.047, 0.053),
            (0.037, -0.086, -0.029, 0.023),
        ]:
            orb(x, y, z, d, d * 0.7, d, "fffdf4", eye, "Catchlight")
        a["eyes"].append(eye)
        ball(
            "Blush", cheek, (j * 0.072, -0.247, 0.018), (0.084, 0.018, 0.036), "ffb19a"
        )
        for k in range(3):
            stroke(
                "Whisker",
                cheek,
                [
                    (j * 0.05, -0.237, -0.043 + k * 0.033),
                    (j * 0.24, -0.258, -0.078 + k * 0.065),
                    (j * (0.52 - 0.048 * k), -0.212, -0.155 + k * 0.125),
                ],
                0.0065,
                "805042",
            )
        fluff(
            "Muzzle",
            head,
            (j * 0.091, -0.514, -0.109),
            (0.154, 0.102, 0.127),
            "fff7e2",
            610,
            0.019,
        )
        paw = ball(
            "Front paw",
            root,
            (j * 0.245, -0.628, 0.102),
            (0.135, 0.17, 0.098),
            "ffb499",
        )
        a["paws"].append(paw)
        for k in [-1, 0, 1]:
            orb(k * 0.061, -0.133, -0.049, 0.063, 0.117, 0.079, "ffb6a2", paw, "Toe")
        ball(
            "Hind paw", root, (j * 0.475, 0.22, 0.086), (0.161, 0.223, 0.083), "ffab91"
        )
    nose = ball("Sniff", head, (0, -0.627, -0.066), (0.074, 0.05, 0.049), PINK)
    a["nose"] = nose
    for j in [-1, 1]:
        stroke(
            "Mouth line",
            head,
            [
                (0, -0.625, -0.114),
                (j * 0.055, -0.623, -0.158),
                (j * 0.122, -0.617, -0.138),
            ],
            0.012,
            DARK,
        )
    return a
