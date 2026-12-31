"""Private motion review from baked Blender meshes and curves. No rendering, no network."""

from pathlib import Path
import base64, gzip, json, sys, subprocess
import bpy, numpy as np

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import script

scene = bpy.context.scene
root = Path(bpy.data.filepath).parent
assert root.is_relative_to(D.parents[2] / "local") and scene.frame_end == 3600
binary = bytearray()


def store(a):
    address = len(binary) // 4
    binary.extend(a.tobytes())
    return address


def matrix(m):
    return [v for row in m.transposed() for v in row]


meshes = {}
primitives = []
items = []
seen = {}


def geometry(o):
    if o.type not in ("MESH", "CURVE", "FONT"):
        return -1
    if o.data not in meshes:
        mesh = o.to_mesh()
        mesh.calc_loop_triangles()
        xyz = np.empty((len(mesh.vertices), 3), np.float32)
        normal = np.empty_like(xyz)
        tris = np.empty((len(mesh.loop_triangles), 3), np.uint32)
        mesh.vertices.foreach_get("co", xyz.ravel())
        mesh.vertices.foreach_get("normal", normal.ravel())
        mesh.loop_triangles.foreach_get("vertices", tris.ravel())
        o.to_mesh_clear()
        if not len(tris):
            return -1
        center = (xyz.min(axis=0) + xyz.max(axis=0)) / 2
        radius = float(np.linalg.norm(xyz - center, axis=1).max())
        meshes[o.data] = len(primitives)
        primitives.append(
            [
                store(np.column_stack((xyz, normal))),
                store(tris),
                tris.size,
                *center.tolist(),
                radius,
            ]
        )
    return meshes[o.data]


def export(o):
    if o in seen:
        return seen[o]
    p = export(o.parent) if o.parent else -1
    m = o.active_material
    bs = m.node_tree.nodes.get("Principled BSDF") if m and m.use_nodes else None
    color = (
        bs.inputs["Base Color"].default_value
        if bs
        else m.diffuse_color
        if m
        else (0.8, 0.8, 0.8, 1)
    )
    color = [round(x ** (1 / 2.2), 4) for x in color[:3]] + [int(o.type == "FONT")]
    label = None
    data = o.animation_data
    curves = data.action.fcurves if data and data.action else []
    tracks = []
    props = {"location": 0, "rotation_euler": 3, "scale": 6, "hide_render": 9}
    for c in curves:
        if c.data_path not in props:
            continue
        points = c.keyframe_points
        arr = np.empty((len(points), 2), np.float32)
        points.foreach_get("co", arr.ravel())
        tracks.append(
            (
                props[c.data_path] + c.array_index,
                store(arr),
                len(points),
                points[0].interpolation == "CONSTANT",
            )
        )
    if o.name.startswith("Title "):
        letters = next(c.data for c in o.children if c.name.startswith("Letters"))
        label = [
            letters.body,
            "".join(str(i.material_index) for i in letters.body_format),
            list(letters.materials[0].diffuse_color)[1] < 0.1,
        ]
    index = seen[o] = len(items)
    defaults = [*o.location, *o.rotation_euler, *o.scale, int(o.hide_render)]
    items.append(
        [
            p,
            geometry(o),
            matrix(o.matrix_parent_inverse if tracks else o.matrix_local),
            color,
            defaults,
            tracks,
            label,
        ]
    )
    return index


for o in scene.objects:
    if o.parent and o.parent.name.startswith("Title "):
        continue
    if o.type == "LIGHT" or (o.hide_render and not o.animation_data):
        continue
    export(o)
meta = dict(
    camera=export(scene.camera), items=items, primitives=primitives, shots=script.CUTS
)


def pack(data):
    return base64.b64encode(gzip.compress(data, compresslevel=3)).decode()


sound = subprocess.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(root / "dialogue.wav"),
        "-c:a",
        "libmp3lame",
        "-b:a",
        "112k",
        "-f",
        "mp3",
        "-",
    ]
)
html = (
    (D / "viewer.html")
    .read_text()
    .replace("DATA_BIN", pack(binary))
    .replace("DATA_JSON", pack(json.dumps(meta, separators=(",", ":")).encode()))
    .replace("AUDIO_BASE", base64.b64encode(sound).decode())
)
(root / "Forhandsvisning.html").write_text(html)
print("Preview", len(items), len(primitives), len(binary), len(html))
