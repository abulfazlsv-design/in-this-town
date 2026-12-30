"""Build and reopen a static Eli rig. No render, voice generation or keyframes."""

import sys
import json
import hashlib
from pathlib import Path
from array import array

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eli


def snapshot(scene):
    def geometry(o):
        data = o.data
        if o.type == "MESH":
            a = array("f", [0]) * (3 * len(data.vertices))
            data.vertices.foreach_get("co", a)
            idx = array("i", [0]) * len(data.loops)
            data.loops.foreach_get("vertex_index", idx)
            return hashlib.sha256(a.tobytes() + idx.tobytes()).hexdigest()
        if o.type == "CURVE":
            return [
                (tuple(p.co), tuple(p.handle_left), tuple(p.handle_right))
                for sp in data.splines
                for p in sp.bezier_points
            ]
        if o.type == "FONT":
            return data.body, data.font.name
        if o.type == "CAMERA":
            return data.lens, data.sensor_width, data.shift_x, data.shift_y
        if o.type == "LIGHT":
            return data.energy, tuple(data.color), data.angle
        return None

    def nodes(mat):
        if not mat.use_nodes:
            return (
                tuple(mat.diffuse_color)
                if hasattr(mat, "diffuse_color")
                else tuple(mat.color)
            )
        return (
            [
                (
                    n.name,
                    n.type,
                    [
                        tuple(i.default_value)
                        if hasattr(i.default_value, "__len__")
                        and not isinstance(i.default_value, str)
                        else i.default_value
                        for i in n.inputs
                        if hasattr(i, "default_value")
                    ],
                )
                for n in mat.node_tree.nodes
            ],
            sorted(
                (l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name)
                for l in mat.node_tree.links
            ),
        )

    return (
        {
            o.name: (
                o.type,
                geometry(o),
                o.hide_render,
                [m.name for m in o.material_slots],
                [(m.name, m.type) for m in o.modifiers],
            )
            for o in scene.objects
        },
        {
            o.name: tuple(x for row in o.matrix_world for x in row)
            for o in scene.objects
        },
        {m.name: nodes(m) for m in bpy.data.materials if m.users},
        nodes(scene.world),
        (
            scene.camera.name,
            scene.render.engine,
            scene.render.resolution_x,
            scene.render.resolution_y,
            scene.cycles.samples,
            scene.cycles.max_bounces,
            scene.view_settings.view_transform,
            scene.view_settings.look,
        ),
    )


def verify(before, scene):
    eli.require_eli(scene)
    after = snapshot(scene)
    if (
        bpy.data.actions
        or bpy.data.libraries
        or not bpy.data.fonts["Poppins Bold"].packed_file
    ):
        raise ValueError("Oväntad animation, resurslänk eller saknat typsnitt")
    if (
        any(v != after[0].get(k) for k, v in before[0].items())
        or before[2:] != after[2:]
    ):
        raise ValueError("Ändrad geometri, material, kamera eller ljus")
    err = max(abs(x - y) for k, m in before[1].items() for x, y in zip(m, after[1][k]))
    if err > 1e-6:
        raise ValueError(f"Förändrad vilopos {err}")
    for i, name in enumerate(eli.CAST):
        for label, parts in eli.bindings(i).items():
            if any(scene.objects[p].parent.name != f"{name}.{label}" for p in parts):
                raise ValueError(label)
    return err


def main():
    out = Path(sys.argv[-1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    target = out / "Eli-V4-Rig.blend"
    if target.exists():
        raise FileExistsError(target)
    sc = bpy.context.scene
    before = snapshot(sc)
    eli.attach(sc)
    verify(before, sc)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target), load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    error = verify(before, sc)
    report = dict(
        source=eli.MODEL_SHA,
        rig=eli.sha(target),
        original_objects=len(before[0]),
        actor_parts={
            n: sum(map(len, eli.bindings(i).values())) for i, n in enumerate(eli.CAST)
        },
        controls_per_actor=list(eli.CONTROLS),
        objects=len(sc.objects),
        max_matrix_error=error,
        actions=len(bpy.data.actions),
        libraries=len(bpy.data.libraries),
        unchanged_visual_data=True,
    )
    (out / "rig-check.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    main()
