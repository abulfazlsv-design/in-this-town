"""Blender 4.3.2. Z upp, figuren tittar längs -Y."""

import bpy as b
import bmesh
import json, sys
from pathlib import Path
from math import sin, cos, pi, sqrt, acos, atan2
from mathutils import Vector
from functools import lru_cache

job = Path(sys.argv[-2])
p = json.loads(job.read_text())
still = int(sys.argv[-1])
b.ops.wm.read_factory_settings(use_empty=True)
sc = b.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 12 if still else 32
sc.cycles.use_denoising = False
sc.render.fps = 30
if p.get("draft"):
    sc.cycles.samples = 7
    sc.cycles.max_bounces = 2
    sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = p.get("size", (1080, 1920))
sc.frame_end = p["frames"]
sc.world = b.data.worlds.new("Himmel")
sc.world.color = (0.39, 0.55, 0.82)
sc.view_settings.look = "AgX - Medium High Contrast"
ink = "201932"
skin = "FFAD70"
white = "FFF4DC"
gold = "FFAE25"
coat = p.get("jacket", "00A99D")


@lru_cache(None)
def material(color):
    m = b.data.materials.new(color)
    m.diffuse_color = [(v / 255) ** 2.2 for v in bytes.fromhex(color)] + [1]
    return m


def attach(o, parent, xyz):
    o.parent = parent
    o.location = xyz
    return o


def pivot(parent, *xyz):
    o = b.data.objects.new("Led", None)
    sc.collection.objects.link(o)
    return attach(o, parent, xyz)


def box(parent, xyz, dims, color, r=0.05):
    mesh = b.data.meshes.new("Block")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=dims, verts=list(bm.verts))
    bm.to_mesh(mesh)
    bm.free()
    o = b.data.objects.new("Block", mesh)
    sc.collection.objects.link(o)
    o.data.materials.append(material(color))
    if r:
        bevel = o.modifiers.new("Rundning", "BEVEL")
        bevel.width = min(r, min(dims) * 0.49)
        bevel.segments = 4
        o.modifiers.new("Normaler", "WEIGHTED_NORMAL")
    return attach(o, parent, xyz)


def street():
    box(None, (0, 0, -0.22), (65, 40, 0.4), "556480")
    for i in range(-10, 11):
        x = i * 3
        box(None, (x, 0, -0.10), (2.99, 4, 0.2), "B8BDCB")
        box(None, (x, 3, 0), (1.6, 0.15, 0.02), white)
        h = 6 + i % 3
        box(
            None,
            (x, 8, h / 2),
            (2.96, 4, h),
            ["FF9166", "56BBCB", "FFCC57", "B097EA"][i % 4],
        )
        for z in [1.4, 4, 6.6][: 2 + (h > 7)]:
            for a in [-0.67, 0.67]:
                box(None, (x + a, 5.97, z), (1.17, 0.16, 1.8), white)
                box(None, (x + a, 5.86, z), (1, 0.1, 1.6), "284878")
                box(None, (x + a, 5.78, z + 0.35), (1, 0.08, 0.07), white)
        for k in range(7):
            box(
                None,
                (x + (k - 3) * 0.41, 5.56, 2.63),
                (0.41, 1, 0.22),
                white if k % 2 else "F74650",
            ).rotation_euler.x = 0.25
        if i % 2:
            box(None, (x, 4.6, 1), (0.32, 0.33, 2), "844537")
            for j in range(3):
                box(
                    None,
                    (x + 0.45 * sin(j * 4), 4.6, 2.5 + 0.45 * j),
                    (1.65, 1.5, 1.55),
                    ["178363", "37BA78", "88D444"][j],
                    0.55,
                )
    b.ops.object.light_add(type="SUN")
    sun = b.context.object
    sun.rotation_euler = (0.62, 0.52, 0.15)
    sun.data.energy = 3.2
    sun.data.color = (1, 0.86, 0.69)
    sun.data.angle = 0.16
    b.ops.object.light_add(type="AREA", location=(3, -4, 6))
    lamp = b.context.object
    lamp.data.energy = 480
    lamp.data.size = 5
    aim(lamp, (3, 0, 2))


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def actor():
    root = pivot(None, 0, 0, 0)
    root.name = p["hero"]
    body = pivot(root, 0, 0, 0)
    box(body, (0, 0, 0.62), (1.14, 0.72, 1.26), coat, 0.14)
    box(body, (0, -0.36, 0.34), (0.78, 0.08, 0.34), "087383")
    box(body, (0, 0.37, 1.1), (1.23, 0.52, 0.52), coat, 0.21)
    head = pivot(body, 0, 0, 1.26)
    box(head, (0, 0, 0.61), (1.43, 1.15, 1.26), skin, 0.24)
    box(head, (0, 0.07, 1.18), (1.58, 1.3, 0.52), ink, 0.19)
    for i in range(4):
        box(
            head,
            (-0.55 + i * 0.35, -0.52, 1.17 + 0.08 * i),
            (0.48, 0.35, 0.42),
            ink,
            0.14,
        ).rotation_euler.y = -0.32
    box(head, (0, 0.07, 1.53), (1.5, 1.18, 0.37), gold, 0.16)
    box(head, (0, 0.02, 1.42), (1.68, 1.37, 0.23), gold, 0.1)
    mouth = box(head, (0, -0.584, 0.32), (0.39, 0.052, 0.23), "531E39", 0.026)
    limbs = []
    for d in (-1, 1):
        box(head, (d * 0.72, 0, 0.54), (0.24, 0.35, 0.36), skin, 0.11)
        eye = pivot(head, d * 0.302, -0.578, 0.63)
        box(eye, (0, 0, 0), (0.145, 0.065, 0.247), ink, 0.032)
        box(eye, (-0.024, -0.035, 0.056), (0.048, 0.019, 0.052), white)
        brow = box(head, (d * 0.31, -0.59, 0.88), (0.28, 0.055, 0.073), ink)
        box(head, (d * 0.45, -0.565, 0.427), (0.18, 0.034, 0.064), "F67E63")
        box(body, (d * 0.17, -0.385, 0.91), (0.043, 0.047, 0.38), white)
        arm = pivot(body, d * 0.76, 0, 1.06)
        box(arm, (0, 0, -0.23), (0.44, 0.62, 0.71), coat, 0.1)
        fore = pivot(arm, 0, 0, -0.56)
        box(fore, (0, 0, -0.22), (0.414, 0.54, 0.56), coat, 0.09)
        box(fore, (0, 0, -0.53), (0.401, 0.49, 0.33), skin, 0.1)
        thigh = pivot(root, d * 0.286, 0, 0)
        shin = pivot(thigh, 0, 0, -0.56)
        for part in (thigh, shin):
            box(part, (0, 0, -0.26), (0.53, 0.59, 0.63), "30345C", 0.085)
        shoe = pivot(shin, 0, 0, -0.56)
        box(shoe, (0, -0.095, -0.05), (0.56, 0.85, 0.31), gold, 0.09)
        box(shoe, (0, -0.095, -0.176), (0.575, 0.86, 0.108), white)
        limbs.append((d, eye, brow, arm, fore, thigh, shin, shoe))
    return root, body, head, mouth, limbs


def poster(m):
    b.ops.mesh.primitive_plane_add(size=1)
    o = b.context.object
    o.rotation_euler.x = pi / 2
    mat = b.data.materials.new("Meme")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = b.data.images.load(m["file"])
    w, h = tex.image.size
    k = min(1.7 / w, 0.94 / h)
    o.scale = (w * k, h * k, 1)
    mat.node_tree.links.new(tex.outputs[0], nodes.get("Principled BSDF").inputs[0])
    o.data.materials.append(mat)
    return o


def pose(t):
    start = distance = 0
    for scene in p["scenes"]:
        if t < start + scene["seconds"]:
            break
        start += scene["seconds"]
        if scene["action"] == "walk":
            distance += scene["seconds"] * 1.6
    elapsed = t - start
    u = elapsed / scene["seconds"]
    action = scene["action"]
    walk = action == "walk"
    phase = elapsed * 2 * pi
    ease = u * u * (3 - 2 * u)
    glance = sin(pi * u) ** 4 if walk else 0
    jump = (
        0.58 * max(0, sin(min(pi, (elapsed + 0.08) * pi / 0.65)))
        if action == "jump"
        else 0
    )
    x = distance + 1.6 * elapsed * walk
    hip = (
        1.235 + jump + (0.064 * sin(phase - 0.14) ** 2 if walk else 0.014 * sin(4 * t))
    )
    root.location = (x, 0, hip)
    root.rotation_euler.z = pi / 2 if walk else 0.08 * sin(t * 3)
    body.rotation_euler = (
        0.048 * walk + 0.012 * sin(2 * phase),
        0.035 * sin(phase) * walk,
        -0.09 * cos(phase) * walk,
    )
    head.rotation_euler = (
        0.038 * sin(2 * phase - 0.65) - 0.065 * glance,
        0.035 * sin(3 * t) + 0.08 * glance,
        -0.32 - 0.47 * glance + 0.055 * cos(phase) if walk else 0.105 * sin(t * 2),
    )
    for d, eye, brow, arm, fore, thigh, shin, shoe in limbs:
        q = (elapsed + (d == 1) * 0.5) % 1
        # 56 % markkontakt. I luften förflyttas foten ett helt steg
        # med noll världshastighet vid både avstamp och landning.
        swing = max(0, (q - 0.56) / 0.44)
        stride = swing**3 * (10 - 15 * swing + 6 * swing**2)
        forward = 1.6 * (0.28 - q + stride) if walk else 0
        lift = 0.175 * sin(pi * swing) ** 2 if walk else 0
        pitch = 0.23 * sin(2 * pi * swing) * sin(pi * swing) ** 2 if walk else 0
        down = hip - 0.23 - lift - jump
        bend = acos(min(1, sqrt(down**2 + forward**2) / 1.12))
        thigh.rotation_euler.x = -atan2(forward, down) - bend
        shin.rotation_euler.x = 2 * bend
        shoe.rotation_euler.x = pitch - thigh.rotation_euler.x - 2 * bend
        strength = min(1, u * 7, (1 - u) * 7)
        swing_arm = cos(2 * pi * q - 0.25) * walk
        arm.rotation_euler = (
            0.46 * swing_arm + 0.06 * walk - 0.1,
            -d * (0.14 + 2.7 * jump),
            0,
        )
        fore.rotation_euler.x = -0.29 + 0.14 * cos(2 * pi * q - 0.55) * walk
        if d == 1 and action == "wave":
            arm.rotation_euler.y -= strength * (2.15 + 0.34 * sin(13 * t))
        if d == -1 and action == "point":
            arm.rotation_euler.x -= 1.35 * strength
        blink = min(1, abs((t + 0.4) % 2.7 - 1.4) / 0.105)
        eye.scale.z = 0.06 + 0.94 * blink**2 * (3 - 2 * blink)
        brow.location.z = 0.84 + 0.08 * (scene["face"] == "shock")
        brow.location.z += glance * (0.065 + 0.035 * d)
        brow.rotation_euler.y = (
            d * dict(shock=0.2, happy=-0.1, worry=0.43)[scene["face"]]
        )
    symbol = next(
        (v for a, z, v in p["mouth"] if a <= t < z),
        "X",
    )
    mouth.scale.x, mouth.scale.z = dict(
        A=(1, 0.13),
        B=(0.95, 0.36),
        C=(1.12, 0.7),
        D=(1, 1.23),
        E=(0.62, 1),
        F=(0.43, 0.56),
        G=(0.88, 0.27),
        H=(0.84, 0.72),
        X=(0.72, 0.14),
    )[symbol]
    for m, o in posters:
        o.hide_render = not m["start"] <= t < m["end"]
        o.location = (x, -1.45, hip + 0.37)

    dx, depth, height, target = dict(
        push=(0.8 - 1.2 * u, 11.8 - 3.1 * min(1, elapsed * 0.96), 2.1, 2.25),
        track=(3.35 + 1.65 * ease, 7.25 - 1.3 * ease, 1.64 + 0.58 * ease, 2.02),
        close=(0.45, 5.3 - 0.4 * u, 3, 2.88),
        orbit=(3 * sin(1.6 * u - 0.8), 10.75, 2.8 - u, 2.05),
    )[scene["shot"]]
    if any(not o.hide_render for _, o in posters):
        depth = max(depth, 7.8)
        target = 2.3
    cam.location = (x + dx, -depth, height)
    for _, poster_obj in posters:
        poster_obj.location.x = x + dx * 1.45 / depth
        poster_obj.rotation_euler.z = atan2(dx, depth)
    aim(cam, (x + (0.18 if walk else 0), 0, target + jump * 0.55))
    cam.data.dof.focus_distance = (cam.location - Vector((x, 0, hip + 1.65))).length


if not p.get("board"):
    street()
    root, body, head, mouth, limbs = actor()
posters = [(m, poster(m)) for m in p["memes"]]
b.ops.object.camera_add()
cam = sc.camera = b.context.object
cam.data.lens = 48
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 3
sc.render.image_settings.file_format = "PNG"
if __name__ == "__main__":
    for frame in ([still] if still else range(1, sc.frame_end + 1)):
        sc.frame_set(frame)
        pose((frame - 1) / 30)
        sc.render.filepath = str(job.parent / f"{frame:05}.png")
        b.ops.render.render(write_still=True)
