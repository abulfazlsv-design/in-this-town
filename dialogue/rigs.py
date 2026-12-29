"""Skapa en T-poserad kopia av de godkända blockfigurerna utan att bygga om geometrin."""

from pathlib import Path
from math import pi
import json, sys
from mathutils import Euler
import bpy as b

sys.path.insert(0, str(Path(__file__).parent))
from performance import rig

sc = b.context.scene
out = Path(sys.argv[-1]).resolve()
out.mkdir(parents=True, exist_ok=True)
prefix = "mixamorig:"
# Plocka bara ut rollfigurerna, inklusive kläder och ansikten.
keep = set()
for name in ("Kim", "Rio"):
    actor = sc.objects[name]
    keep.update([actor, *actor.children_recursive])
for o in list(sc.objects):
    if o not in keep:
        b.data.objects.remove(o, do_unlink=True)


def bind(part, arm, bone):
    world = part.matrix_world.copy()
    part.parent = arm
    part.parent_type = "BONE"
    part.parent_bone = prefix + bone
    part.matrix_world = world


def build(name, x):
    root, body, head, arms, legs = rig(name)
    root.location = (x, 0, 0)
    root.rotation_euler = body.rotation_euler = head.rotation_euler = (0, 0, 0)
    for i, side in enumerate((-1, 1)):
        legs[i].rotation_euler = (0, 0, 0)
        arms[i].rotation_euler = (0, -side * pi / 2, 0)
    b.context.view_layer.update()
    refs = {o: o.matrix_world.copy() for o in root.children_recursive}
    arm = b.data.objects.new(name + "_Rig", b.data.armatures.new(name + "_Skeleton"))
    sc.collection.objects.link(arm)
    arm.location = root.location
    arm.data.display_type = "STICK"
    b.context.view_layer.objects.active = arm
    arm.select_set(True)
    b.ops.object.mode_set(mode="EDIT")

    def bone(label, a, z, parent=None):
        bones = arm.data.edit_bones
        obj = bones.new(prefix + label)
        obj.head = a
        obj.tail = z
        if parent:
            obj.parent = bones[prefix + parent]

    previous = None
    for label, a, z in [
        ("Hips", 2.04, 2.25),
        ("Spine", 2.25, 2.72),
        ("Spine1", 2.72, 3.13),
        ("Spine2", 3.13, 3.85),
        ("Neck", 3.85, 4.05),
        ("Head", 4.05, 5.4),
    ]:
        bone(label, (0, 0, a), (0, 0, z), previous)
        previous = label
    for sign, side in [(-1, "Right"), (1, "Left")]:
        for suffix, start, end, parent in [
            ("Shoulder", 0.32, 1.42, "Spine2"),
            ("Arm", 1.42, 2.19, side + "Shoulder"),
            ("ForeArm", 2.19, 2.49, side + "Arm"),
            ("Hand", 2.49, 2.99, side + "ForeArm"),
        ]:
            bone(side + suffix, (start * sign, 0, 3.59), (end * sign, 0, 3.59), parent)
        hip = 0.484 * sign
        bone(side + "UpLeg", (hip, 0, 2.04), (hip, 0, 1.04), "Hips")
        bone(side + "Leg", (hip, 0, 1.04), (hip, 0, 0.24), side + "UpLeg")
        bone(side + "Foot", (hip, 0, 0.24), (hip, -0.56, 0.24), side + "Leg")
        bone(side + "ToeBase", (hip, -0.56, 0.24), (hip, -0.68, 0.24), side + "Foot")
    b.ops.object.mode_set(mode="OBJECT")
    b.context.view_layer.update()
    bind(root, arm, "Hips")
    bind(body, arm, "Spine")
    bind(head, arm, "Head")
    for i, side in enumerate(("Right", "Left")):
        bind(arms[i], arm, side + "Arm")
        bind(legs[i], arm, side + "UpLeg")
    b.context.view_layer.update()
    assert all(
        max(
            abs(a - b)
            for row1, row2 in zip(mat, o.matrix_world)
            for a, b in zip(row1, row2)
        )
        < 1e-4
        for o, mat in refs.items()
    )
    # Kontrollera rotation i ett belastat ben och återställ T-posen.
    joint = arm.pose.bones[prefix + "RightArm"]
    hand = max(arms[0].children, key=lambda o: abs(o.location.z))
    start = hand.matrix_world.translation.copy()
    joint.rotation_quaternion.rotate(Euler((0.32, 0, 0.21)))
    b.context.view_layer.update()
    assert (hand.matrix_world.translation - start).length > 0.12
    joint.rotation_quaternion.identity()
    b.context.view_layer.update()
    assert (hand.matrix_world.translation - start).length < 1e-4
    print(name, len(arm.data.bones), "bones; rest pose and rotation OK")
    return arm


kim = build("Kim", -3.45)
rio = build("Rio", 3.45)
mapping = {bone.name.split(":")[-1]: bone.name for bone in kim.pose.bones}
(out / "mixamo.json").write_text(json.dumps(mapping, indent=2))
b.ops.wm.save_as_mainfile(filepath=str(out / "Kim-Rio.blend"), compress=True)
