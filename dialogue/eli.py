"""The only source of production visuals. The approved Blender file is immutable."""

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "assets/Eli-Soft-v4.blend"
REFERENCE = MODEL.with_suffix(".png")
STYLE = "Eli-Soft-v4"
CAST = ("Eli", "Crowd")
MODEL_SHA = "a994502473a20353472fd836baa4fbfb1e2860c401d36f3ab9374caebfe7c0e3"
IMAGE_SHA = "80b55bb90ce932e5949fda1dabab24a0a060abd7efac095881fb621a0baf23bc"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source():
    if sha(MODEL) != MODEL_SHA:
        raise ValueError("Fel Blender-original. Eli V4 krävs.")
    return MODEL


def verified_cast(scene):
    if not scene.get("shot"):
        return len(scene.objects) == 2201
    if scene["shot"] in ("last100-v1", "last100-120", "forgotten", "fluffy"):
        full = scene["shot"] == "last100-120"
        actors = ("Kai", "Prince", "Bea", "Jay", "Rue")
        if full:
            actors += ("Kit", "Finn", "Mother", "Doctor", "Cash")
        frames = 3600 if full else 450
        if scene["shot"] == "forgotten":
            actors = ("Kai", "Rue", "Boss", "New")
            frames = 1200
        if scene["shot"] == "fluffy":
            actors = ("Finn", "Mother", "Bea", "Jay", "Rue", "Kai")
            frames = 1500
            if "Hamster.Head" not in scene.objects:
                return False
        return (
            scene.get("rig_sha256") == RIG_SHA
            and len(scene.objects) == scene.get("v4_objects")
            and (scene.frame_start, scene.frame_end, scene.render.fps)
            == (1, frames, 30)
            and (scene.render.resolution_x, scene.render.resolution_y) == (540, 960)
            and all(
                f"{name}.Head.001" in scene.objects
                and scene.objects[f"{name}.Head.001"].data
                == scene.objects["Head.001"].data
                and all(f"{name}.{control}" in scene.objects for control in CONTROLS)
                for name in actors
            )
        )
    if scene["shot"] != "hello-v1" or len(scene.objects) != 2258:
        return False
    # Only the existing Crowd hierarchy may be instanced in this shot.
    root = scene.objects["Crowd"]
    if len(root.children_recursive) != 56:
        return False
    for part in [root, *root.children_recursive]:
        copy = scene.objects.get(passer_name(part.name))
        if (
            copy is None
            or copy.data != part.data
            or copy.type != part.type
            or (copy.parent.name if copy.parent else None)
            != (passer_name(part.parent.name) if part.parent else None)
        ):
            return False
    return True


def passer_name(name):
    return "Passer" + name[5:] if name.startswith("Crowd") else "Passer." + name


def require_eli(scene):
    import bpy

    if (
        scene.get("visual_standard") != STYLE
        or scene.get("source_sha256") != MODEL_SHA
        or bpy.data.libraries
        or any(name not in scene.objects for name in CAST)
        or not verified_cast(scene)
        or any(
            f"{name}.{control}" not in scene.objects
            for name in CAST
            for control in CONTROLS
        )
    ):
        raise ValueError("Endast förberedda Eli V4-scener stöds.")


# Positions are in actor-local coordinates in the supplied, slightly asymmetric pose.
# Children stay rigid so that the rounded silhouette and existing normals survive.
CONTROLS = {
    "Torso": (None, (0, 0, 2.1)),
    "Head": ("Torso", (0, 0, 4)),
    "Mouth": ("Head", (0, -0.685, 4.35)),
    "Eye.R": ("Head", (-0.211, -0.738, 4.645)),
    "Eye.L": ("Head", (0.211, -0.738, 4.645)),
    "Shoulder.R": ("Torso", (-1.5, 0, 3.8)),
    "Shoulder.L": ("Torso", (1.5, 0, 3.8)),
    "Hip.R": (None, (-0.5, 0, 1.98)),
    "Hip.L": (None, (0.5, 0, 1.98)),
    "Foot.R": ("Hip.R", (-0.5, 0, 0.4)),
    "Foot.L": ("Hip.L", (0.5, 0, 0.4)),
}


def bindings(index):
    """Match exact model parts, including off-origin hair, shirt star and face curves."""

    def part(kind, n=0):
        per_actor = {
            "Ball": 8,
            "Block": 11,
            "Stroke": 3,
            "Sculpted lock": 14,
            "Sleeve": 2,
            "Arm": 2,
            "Trouser": 2,
        }
        i = index * per_actor.get(kind, 1) + n
        return kind if not i else f"{kind}.{i:03}"

    groups = {
        "Torso": [
            part("Shirt"),
            part("Ball"),
            part("Star"),
            part("Block", 8),
            part("Block", 9),
        ],
        "Head": [
            part("Head"),
            *[part("Ball", k) for k in (1, 2, 5, 6, 7)],
            *[part("Sculpted lock", k) for k in range(14)],
        ],
        "Mouth": [
            part("Ball", 3),
            part("Ball", 4),
            part("Block", 10),
            part("Stroke", 2),
        ],
    }
    for i, side in enumerate(("R", "L")):
        groups["Eye." + side] = [part("Stroke", i)]
        groups["Shoulder." + side] = [
            part("Arm", i),
            part("Sleeve", i),
            part("Block", 4 * i + 3),
        ]
        groups["Hip." + side] = [part("Trouser", i)]
        groups["Foot." + side] = [part("Block", 4 * i + k) for k in range(3)]
    return groups


def attach(scene):
    import bpy
    from mathutils import Matrix, Vector

    if (
        Path(bpy.data.filepath).resolve() != source()
        or bpy.data.libraries
        or len(scene.objects) != 2179
        or bpy.data.actions
    ):
        raise ValueError("Fel scen eller länkade resurser")
    for idx, name in enumerate(CAST):
        root = scene.objects[name]
        groups = bindings(idx)
        if {o.name for o in root.children} != {
            part for parts in groups.values() for part in parts
        }:
            raise ValueError(f"Oväntade delar för {name}")
        controls = {}
        for label, (parent, pivot) in CONTROLS.items():
            ctl = bpy.data.objects.new(f"{name}.{label}", None)
            scene.collection.objects.link(ctl)
            ctl.parent = controls[parent] if parent else root
            ctl.empty_display_type = "CIRCLE"
            ctl.empty_display_size = (
                0.14 if label.startswith(("Eye", "Mouth")) else 0.34
            )
            ctl.location = Vector(pivot) - (
                Vector(CONTROLS[parent][1]) if parent else Vector()
            )
            ctl.hide_render = True
            controls[label] = ctl
            for part in groups[label]:
                obj = scene.objects[part]
                inverse = obj.matrix_parent_inverse.copy()
                obj.parent = ctl
                obj.matrix_parent_inverse = Matrix.Translation(-Vector(pivot)) @ inverse
    scene["visual_standard"] = STYLE
    scene["source_sha256"] = MODEL_SHA
    bpy.context.view_layer.update()
    require_eli(scene)


RIG = MODEL.with_name("Eli-V4-Rig.blend")
RIG_SHA = "562429d03ec12cb20ef96d7ccbd24b00e128e9a42929686e022ce766128e55dd"


def rig_source():
    if sha(RIG) != RIG_SHA:
        raise ValueError("Fel version av Eli-riggen")
    return RIG


def check_scene_file(path):
    """Reject earlier working copies before Blender even opens them."""
    import json

    if path.resolve() == RIG.resolve():
        rig_source()
        return
    record = json.loads(path.with_name("timing.json").read_text())
    if record.get("visual_standard") != STYLE or record.get("scene_sha256") != sha(
        path
    ):
        raise ValueError("Fel scen. Förbered en ny Eli V4-arbetskopia.")
