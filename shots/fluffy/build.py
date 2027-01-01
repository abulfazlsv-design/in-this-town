"""Shared V4 look builder. Add --episode after the output directory to bake the full take."""

import sys, bpy, math
from pathlib import Path
from mathutils import Vector

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
sys.path[:0] = [
    str(p)
    for p in (
        D,
        D.parent / "forgotten",
        D.parent / "last100/episode",
        D.parent / "last100",
        ROOT / "dialogue",
    )
]
import eli, actors, world, action, overlay, market, hamster
from action import key
from world import box, orb
from performance import pose_for_frame

episode_mode = "--episode" in sys.argv
s = bpy.context.scene
if (
    Path(bpy.data.filepath).resolve() != eli.rig_source()
    or bpy.app.version != (4, 3, 2)
    or bpy.data.actions
):
    raise ValueError("Use the unmodified V4 rig")
eli.require_eli(s)
out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if not out.is_relative_to(ROOT / "local/fluffy"):
    raise ValueError(out)
out.mkdir(parents=True, exist_ok=True)
s.frame_start, s.frame_end = 1, 5
s.render.fps = 30
s.render.fps_base = 1
s.render.resolution_x, s.render.resolution_y = 540, 960
s.render.resolution_percentage = 100
s.render.use_persistent_data = True
s.render.use_sequencer = False
s.render.filepath = "//stills/##"
s.cycles.device = "GPU"
s.render.image_settings.compression = 8
s.render.image_settings.file_format = "PNG"
s.render.dither_intensity = 1
s.camera.data.clip_end = 185
s.camera.data.dof.use_dof = True
s["shot"] = "fluffy-looks"
s["rig_sha256"] = eli.RIG_SHA
s["stage"] = "Five separate poses. No approved timing or voices."
world.city()
market.district()
market.stand(4.44, 1.26)
market.crate(-4.84, 1.06)
# Diffuse bounce for faces under awnings.
bounce = bpy.data.lights.new("Market bounce", "AREA")
bounce.energy = 300
bounce.color = (1, 0.924, 0.838)
bounce.shape = "DISK"
bounce.size = 9
light = bpy.data.objects.new("Market bounce", bounce)
s.collection.objects.link(light)
light.location = (-4.4, -5.7, 7.4)
light.rotation_euler = (
    (Vector((-2.9, 1, 3.2)) - light.location).to_track_quat("-Z", "Y").to_euler()
)
roles = {
    n: actors.ROLES[n]
    for n in ("Finn", "Mother", "Bea", "Jay", "Rue", "Kai", "Eli", "Crowd")
}
A = actors.ensemble(roles)


def fit_jacket(actor, color):
    """Keep the original hand and cover the shoulder pivot as the arm rises."""
    for side, sign in (("R", -1), ("L", 1)):
        joint = actor["Shoulder." + side]
        box(
            sign * 1.195,
            0,
            1.50,
            0.924,
            1.01,
            0.839,
            color,
            0.245,
            name="Shoulder seam",
            p=actor["Torso"],
        )
        # The long sleeve's rounded corners exposed the square arm underneath.
        box(
            0, 0, -0.54, 1.047, 1.069, 1.501, color, 0.092, name="Inner sleeve", p=joint
        )
        for part in joint.children:
            if "Cuff" in part.name:
                part.scale.x = 1.13
                part.scale.y = 1.134
                part.scale.z = 1.16


for name in ("Eli", "Bea", "Finn"):
    fit_jacket(A[name], actors.ROLES[name][0])

# A closed smile uses the same three points, material and stroke as the V4 lip.
lip = A["Eli"]["lip"]
lip.data = lip.data.copy()
lip.shape_key_add(name="Neutral")
smile = lip.shape_key_add(name="Closed smile")
for i, pt in enumerate(smile.data):
    for attr in ("co", "handle_left", "handle_right"):
        v = getattr(pt, attr)
        v.z += 0.061 if i != 1 else -0.012
        v.x *= 1.34
if not episode_mode:
    for f, val in ((1, 0.0), (5, 1.0)):
        smile.value = val
        smile.keyframe_insert(data_path="value", frame=f)

H = hamster.build()
pouch = box(0, -1.11, 0.538, 1.4, 0.221, 0.524, "1b1f33", 0.13, p=A["Eli"]["Torso"])
rim = box(0, -1.14, 0.757, 1.42, 0.236, 0.093, "363950", 0.04, p=A["Eli"]["Torso"])
sides = [
    box(dx, -0.815, 0.53, 0.141, 0.557, 0.51, "1b1f33", 0.07, p=A["Eli"]["Torso"])
    for dx in [-0.612, 0.612]
]
if not episode_mode:
    for obj in (pouch, rim, *sides):
        for prop in ["hide_render", "hide_viewport"]:
            key(obj, prop, 1, True)
            key(obj, prop, 5, False)
pastry = orb(0, 0, 0, 1.07, 0.59, 0.274, "ffac29", name="Beef patty")
for i in range(-5, 6):
    orb(
        0.088 * i,
        -0.229 * math.sqrt(1 - (i / 6) ** 2),
        0.049,
        0.056,
        0.117,
        0.072,
        "e48823",
        pastry,
        "Crimp",
    )
if not episode_mode:
    for prop in ["hide_render", "hide_viewport"]:
        for f, hide in [(1, True), (4, False), (5, True)]:
            for part in (pastry, *pastry.children):
                key(part, prop, f, hide)
cam = s.camera


def view(f, name, pos, aim, lens, stop, focus):
    s.timeline_markers.new(name, frame=f)
    key(cam, "location", f, pos)
    key(
        cam,
        "rotation_euler",
        f,
        (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(),
    )
    for prop, val in [
        ("lens", lens),
        ("dof.aperture_fstop", stop),
        ("dof.focus_distance", (Vector(pos) - Vector(focus)).length),
    ]:
        if prop == "lens":
            cam.data.lens = val
        else:
            setattr(cam.data.dof, prop.split(".")[1], val)
        cam.data.keyframe_insert(data_path=prop, frame=f)


def pose(f):
    cast = pose_for_frame(A, f, dict(slots=[]), [])
    # The figures remain the same V4 instances across the five camera positions.
    if f < 4:
        cast(
            "Eli",
            -2.27,
            2.14,
            -0.43,
            head=(0.23, -0.17, -0.18),
            tilt=0.078,
            gaze=(-0.85, -0.83),
            arms=(-0.13, -0.31),
            wide=(0.093, 0.33),
            brow=0.73,
            shock=0.91,
        )
    elif f == 4:
        cast(
            "Eli",
            2.62,
            -1.23,
            0.116,
            head=(0.18, 0.15, -0.41),
            gaze=(-0.59, -0.84),
            arms=(-1.28, -0.43),
            wide=(0.17, 0.23),
            turn=(0.31, 0.05),
            brow=0.83,
            shock=0.97,
        )
    else:
        cast(
            "Eli",
            -1.42,
            -3.54,
            0.06,
            head=(0.18, -0.21, -0.11),
            arms=(-0.45, -0.56),
            wide=(2.06, 1.21),
            gaze=(0.28, -0.87),
            tilt=0.035,
            twist=0.117,
            weight=-0.138,
            brow=0.72,
            shock=0.42,
        )
    cast(
        "Mother",
        -7.99,
        1.39,
        0.31,
        head=(0.12, -0.11, 0.27),
        arms=(-0.13, -1.765 if f == 1 else -0.11),
        turn=(0, 0.38 if f == 1 else 0.64),
        wide=(0.16, 0.11),
        gaze=(0.81, -0.71),
        brow=-0.87,
        tilt=0.045,
        shock=0.56,
    )
    cast(
        "Crowd",
        4.52,
        3.33,
        -0.1,
        arms=(-1.17, -0.56),
        wide=(0.13, 0.14),
        head=(0.06, -0.12, -0.26),
        gaze=(-0.73, -0.32),
        brow=0.35,
    )
    cast(
        "Jay",
        8.55,
        -4.21,
        -0.76,
        arms=(-1.93, -1.42),
        wide=(0.31, 0.44),
        head=(-0.21, 0.17, -0.37),
        twist=0.19,
        weight=0.13,
        shock=0.42,
    )
    cast(
        "Bea",
        3.04 if f == 3 else 14.07,
        -6.76,
        -0.55,
        arms=(-1.35, -2.16),
        wide=(0.68, 0.33),
        head=(-0.08, 0.24, 0.08),
        twist=-0.27,
        weight=-0.117,
        brow=0.77,
    )
    cast(
        "Kai",
        -12.14,
        -6.64,
        0.72,
        arms=(-0.54, -1.42),
        wide=(0.43, 0.5),
        head=(-0.12, 0.06, 0.24),
        weight=0.11,
    )
    cast(
        "Rue",
        -8.28,
        -3.8,
        -1.09,
        arms=(-2.33, -0.49),
        wide=(0.25, 0.33),
        head=(0.026, -0.17, -0.09),
        twist=0.15,
    )
    cast(
        "Finn",
        -1.83 if f == 3 else -17.32,
        -10.07,
        1.21,
        walk=(-0.69, 2.45, 7, 0.68),
        head=(0.013, 0.09, 0.55),
    )
    eli = A["Eli"]
    torso = eli["root"].matrix_basis @ eli["Torso"].matrix_basis
    hand = torso @ eli["Shoulder.R"].matrix_basis @ Vector((0, -0.34, -1.82))
    key(pastry, "location", f, hand + Vector((0.12, 0, 0.18)))
    key(pastry, "rotation_euler", f, (0.61, -0.23, 0.29))
    h = H["root"]
    if f == 5:
        key(h, "location", f, torso @ Vector((0, -0.72, 0.474)))
        key(h, "rotation_euler", f, torso.to_euler())
        key(h, "scale", f, (0.607,) * 3)
    else:
        key(h, "location", f, (-4.84, 1.06, 2.326))
        key(h, "rotation_euler", f, (0, 0, -0.42 if f == 1 else 0.041))
        key(h, "scale", f, (1, 1, 1))
    key(
        H["head"],
        "rotation_euler",
        f,
        (
            -0.24 if f == 2 else -0.13,
            -0.11 if f == 2 else 0.13,
            -0.19 if f == 1 else 0.025,
        ),
    )
    for j, c in enumerate(H["cheeks"]):
        key(c, "scale", f, (1.104, 1, 1.08) if f == 2 else (1, 1, 1))
        key(
            H["ears"][j],
            "rotation_euler",
            f,
            (0.15, (-1 + 2 * j) * (0.25 + 0.035 * f), (-1 + 2 * j) * 0.22),
        )
    if f == 1:
        view(
            f,
            "Mom points",
            (-4.67, -8.13, 3.71),
            (-5.03, 1.15, 3.77),
            23,
            1.7,
            (-4.84, 0.5, 3.35),
        )
    if f == 2:
        view(
            f,
            "Fluffy",
            (-4.755, -2.52, 3.99),
            (-4.84, 0.6, 3.18),
            33,
            0.44,
            (-4.84, 0.32, 3.35),
        )
    if f == 3:
        view(
            f,
            "Market street",
            (6.45, -26.44, 8.95),
            (-2.27, 3.91, 6.75),
            21,
            6,
            (-1, 1, 6),
        )
    if f == 4:
        view(
            f,
            "Patties",
            (2.93, -8.48, 4.08),
            (3.18, -1.2, 3.78),
            26,
            1.7,
            (2.43, -1.9, 4.21),
        )
    if f == 5:
        view(
            f,
            "Pocket",
            (-0.65, -10.67, 3.36),
            (-1.56, -3.78, 3.68),
            35,
            1.38,
            (-1.48, -4.41, 3.55),
        )


if episode_mode:
    import episode

    episode.bake(s, out, A, H, pastry, (pouch, rim, *sides), smile)
else:
    for f in range(1, 6):
        pose(f)
    # One type specimen using only the supplied punchline. No estimated speech timing.
    caption = overlay.title("ME FLUFFY.", "ffffff", (3, 10))
    bpy.context.view_layer.update()
    width = max(
        max(v[0] for v in o.bound_box) - min(v[0] for v in o.bound_box)
        for o in caption.children
    )
    screen = 36 / 33
    scale = 0.73 * screen * 9 / 16 / width
    key(caption, "scale", 2, (scale * 2.7,) * 3)
    for f, loc in [(1, (0, 0, 2)), (2, (0, screen * 0.29 * 2.7, -2.7)), (3, (0, 0, 2))]:
        key(caption, "location", f, loc)
    action.flush()
    for item in bpy.data.actions:
        for fc in item.fcurves:
            for pt in fc.keyframe_points:
                pt.interpolation = "CONSTANT"
    s.frame_set(2)
    s["v4_objects"] = len(s.objects)
    assert not bpy.data.libraries and not bpy.data.sounds
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Fluffy.blend"), compress=True)
