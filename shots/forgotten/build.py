"""Bake the forty-second Sunny Buns episode, never render or call an API."""

from pathlib import Path
import json, sys, bpy, math
from math import sin, cos, pi
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storyboard import ROOT, FPS, END, CUTS, guide, frame
import eli, camera, action, overlay, world, diner
from contact import Contact
from action import key
from motion import ease, curve
from performance import pose_for_frame
from diner import X, box, sign

s = bpy.context.scene
if (
    Path(bpy.data.filepath).resolve() != eli.rig_source()
    or bpy.app.version != (4, 3, 2)
    or bpy.data.actions
):
    raise ValueError("Start from the verified V4 rig")
eli.require_eli(s)
out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if not out.is_relative_to(ROOT / "local/forgotten") or (out / "Silent.blend").exists():
    raise ValueError("Choose a new private take")
out.mkdir(parents=True, exist_ok=True)
plan = (
    json.loads((out / "audio.json").read_text())
    if (out / "audio.json").exists()
    else guide()
)
s["shot"] = "forgotten"
s["rig_sha256"] = eli.RIG_SHA
s.frame_start, s.frame_end = 1, END
s.render.fps = FPS
s.render.fps_base = 1
s.render.resolution_x, s.render.resolution_y = 540, 960
s.render.resolution_percentage = 100
s.render.use_persistent_data = True
s.render.use_sequencer = False
s.render.filepath = "//frames/#####"
s.cycles.device = "GPU"
s.render.image_settings.compression = 8
s.render.image_settings.file_format = "PNG"
s.render.dither_intensity = 1
s.camera.data.clip_end = 88
world.city()
diner.diner()
A = diner.cast()
contacts = {n: Contact(A[n]) for n in ("Eli", "Crowd")}
ingredients = [[diner.layer(k) for k in ("base", "patty", "lid")] for i in range(2)]
flames = diner.flames()
badge = box(
    0.23, -0.683, 1.176, 0.997, 0.067, 0.301, world.GOLD, 0.026, p=A["Eli"]["Torso"]
)
letter = sign("MANAGER", 0.23, -0.724, 1.176, 0.158, world.INKBLUE, A["Eli"]["Torso"])
for obj in (badge, letter):
    for attr in ("hide_render", "hide_viewport"):
        for at, hide in [(1, True), (frame(32.72), False), (frame(39.33), True)]:
            key(obj, attr, at, hide)
for start, title, *_ in CUTS:
    s.timeline_markers.new(title, frame=frame(start))
for row in plan["slots"]:
    s.timeline_markers.new(row["file"], frame=frame(row["start"]))


def camera_move(t, f):
    i = max(k for k, c in enumerate(CUTS) if f >= frame(c[0]))
    start, title, focus, first, last, drift = CUTS[i]
    end = CUTS[i + 1][0] if i + 1 < len(CUTS) else 40
    u = ease((t - start) / (end - start))
    aim = Vector(focus) + u * Vector(drift)
    if title != "Town":
        aim.x += X
    eye = aim + Vector(first).lerp(Vector(last), u)
    if title == "Flare":
        eye.z += 0.072 * sin(t * 34) * math.exp(-t * 5)
    key(s.camera, "location", f, eye)
    key(s.camera, "rotation_euler", f, (aim - eye).to_track_quat("-Z", "Y").to_euler())


def play(f):
    time = (f - 1) / FPS
    # Return to the opening tableau behind a match cut on the punchline.
    t = time if time < 39.33 else time - 40

    def ramp(a, b):
        return ease((t - a) / (b - a))

    def beat(at, w=0.215):
        return 1 - ease(abs(t - at) / w)

    def window(a, b, w=0.21):
        return ramp(a, a + w) - ramp(b - w, b)

    pose = pose_for_frame(A, f, plan, [])
    for idx, n in enumerate(("Kai", "Rue")):
        pose(
            n,
            -7.2 + idx * 6.8,
            1.24 + idx * 1.99,
            pi / 2 if idx == 0 else -pi / 2,
            walk=(3.91, 2.4 + idx * 0.35, 5, 0.75),
            head=(0.04, 0, 0.24),
        )
    congratulate = window(29, 33.72, 0.38)
    point = window(0.55, 1.99) + window(34.85, 37.22)
    bark = beat(0.87) + beat(1.43) + beat(1.78) + beat(34.24) + beat(35.56)
    pose(
        "Boss",
        X - 4.9,
        0.13,
        0.43,
        head=(0.085 + 0.15 * bark, 0.07 * sin(6 * t), 0.17),
        arms=(
            -0.18 - 0.7 * congratulate - 0.11 * bark,
            -0.24 - 1.16 * point - 1.67 * congratulate - 0.19 * bark,
        ),
        wide=(0.1, 0.14 + 0.39 * point + 0.57 * congratulate),
        tilt=0.12 * bark,
        weight=0.073 * point,
        gaze=(0.87, -0.47 * point),
        brow=0.23 - 1.26 * point + 0.56 * congratulate,
        shock=0.23 + 0.61 * bark + 0.32 * point,
    )
    hi = window(35.64, 37.84, 0.39)
    pose(
        "New",
        X + (9.5 if t > 34 else 22),
        0.04,
        -0.22,
        travel=(35.04, 1.83, 7, -4.58, 0),
        arms=(-0.15 - 2.37 * hi, -0.14),
        wide=(0.15 + hi * (0.51 + 0.23 * sin(14 * t)), 0.1),
        head=(0.13 * beat(36.8), 0.13 * hi, -0.24),
        brow=0.69,
        gaze=(-0.85, 0),
    )
    alarm = 1 - ramp(0.72, 1.96)
    doubt = window(1.93, 4.23, 0.42)
    lost = window(6.7, 11.86, 0.34)
    turn = (
        window(16.03, 20.23, 0.39) + window(21.54, 22.69) + window(35.39, 37.64, 0.35)
    )
    joy = window(27.27, 34.4, 0.51)
    panic = window(36.94, 39.6, 0.47)
    for k, n in enumerate(("Eli", "Crowd")):
        u = t - (0.48 if n == "Eli" else 0)
        itch = curve(u, (21.26, 0), (21.89, 1), (22.91, 1), (23.43, 0))
        scratch = itch * sin((u - 21.92) * 19)
        stack = 0
        # The right arm brings ingredients in from the side, pitching up to release.
        drops = ([12.94, 14.24, 15.46] if k == 0 else []) + [19.09, 20.68, 25.79]
        for at in drops:
            v = (t if at < 17 else u) - at
            stack += curve(
                v,
                (-1, 0),
                (-0.74, 0.34),
                (-0.43, 1),
                (-0.32, 1.18),
                (-0.19, 0.87),
                (0.21, 0),
            )
        shove = window(16.3, 17.13, 0.34) if k == 0 else 0
        glance = beat(7.43) + beat(9.49) + beat(13.45) + beat(15.71)
        if k == 0:
            gasp = beat(0.5, 0.43) + beat(2.31) + beat(8.17, 0.41) + beat(37.56, 0.31)
            down = (
                window(8, 16.48, 0.5)
                + window(19.9, 21.64)
                + window(24.1, 28.27)
                + window(32.58, 33.89)
            )
            nod = beat(27.88) + beat(28.44) + beat(30.58) + beat(31.67)
            yaw = (
                -0.47 * doubt
                + 0.63 * turn
                - 0.52 * window(29.13, 32.45)
                - 0.21 * window(33.91, 35.61)
            )
            arms = (
                -0.064
                - 0.89 * alarm
                - 1.3 * doubt
                - 0.5 * lost
                - 0.57 * joy
                - 1.08 * shove,
                -0.09
                - 1.66 * alarm
                - 0.97 * doubt
                - 0.85 * lost
                - 0.63 * joy
                - 1.04 * panic,
            )
            shock = min(
                1,
                0.13
                + 0.75 * alarm
                + 0.71 * gasp
                + 0.6 * doubt
                + 0.55 * lost
                + 0.77 * panic
                + 0.5 * glance,
            )
            tilt = 0.134 * down - 0.15 * alarm - 0.096 * panic + 0.077 * nod
            head = (
                0.24 * down - 0.14 * gasp + 0.17 * nod,
                0.24 * doubt - 0.19 * lost + 0.13 * glance + 0.13 * panic,
                yaw,
            )
            gaze = (
                min(1, 1.3 * turn - 0.88 * doubt - 0.91 * window(29, 32.5)),
                -0.83 * down - 0.62 * alarm + 0.17 * panic,
            )
            brow = 0.11 + 0.93 * doubt - 0.68 * lost + 0.75 * panic + 0.38 * glance
            weight = 0.13 * turn - 0.12 * doubt + 0.1 * glance - 0.11 * panic
            walk = None
        else:
            arms = (-0.13, -0.11)
            shock = 0.06 + 0.48 * itch
            tilt = 0.037
            head = (0.21 - 0.22 * itch, 0.04, -0.12 - 0.43 * window(17, 18.3))
            gaze = (-0.49, -0.53)
            brow = 0.18 + 0.51 * itch
            weight = 0.01
            walk = (28.43, 2.61, 7, 9, 0)
        pose(
            n,
            X + 4.9 * k,
            0.05,
            head=(head[0], head[1] + itch * 0.095, head[2]),
            arms=(arms[0] - 1.12 * stack, arms[1] - 2.98 * itch + 0.065 * scratch),
            wide=(
                0.085 + 0.29 * (doubt + alarm) if not k else 0.085,
                0.1 - 0.20 * itch + (0.53 * (doubt + alarm + panic) if not k else 0),
            ),
            turn=(0.52 * stack - 0.32 * shove, 0),
            weight=weight - 0.084 * stack,
            shock=shock,
            brow=brow,
            tilt=tilt + 0.098 * stack,
            gaze=gaze,
            twist=0.091 * stack,
            travel=walk,
            wink=beat(7.22, 0.119) if not k else 0,
        )
        a = A[n]
        if itch > 0.93:
            contacts[n].scratch(f, itch)
        hand = (
            a["root"].matrix_basis
            @ a["Torso"].matrix_basis
            @ a["Shoulder.R"].matrix_basis
            @ Vector((0, -0.06, -1.89))
        )
        for j, part in enumerate(ingredients[k]):
            x = X + 4.9 * k - 0.48
            bad = k == 0 and 11.84 <= t < 17.15
            opening = k == 0 and t < 7
            arrive = (
                [14.24, 15.46, 12.94][j]
                if bad
                else [19.09, 20.68, 25.79][j] + (0.48 if not k else 0)
            )
            at = t - arrive
            height = ([0.42, 0.74, 0] if bad else [0, 0.32, 0.76])[j]
            target = Vector((x, -1.92, 2.51 + height))
            angle = pi if bad and j == 2 else 0
            if angle:
                target.z += 0.423
            if bad:
                target.x += 0.145 * (j + 1) * (-1 if j == 2 else 1)
                target.x -= 2.38 * ramp(16.57, 17.12)
            if opening:
                at = 1
            if at < -0.81 or (k == 1 and t < 17):
                pos = Vector((x, -1.92, -90))
            elif at < -0.37:
                pos = hand + Vector((-0.14, -0.47, 0.26))
            elif at < 0:
                v = (at + 0.37) / 0.37
                pos = release[k, j].lerp(target, v)
                pos.z += 0.69 * 4 * v * (1 - v)
                if angle:
                    angle *= ease(v)
            else:
                pos = target
                pos.z += 0.075 * max(0, sin(at * 19)) * max(0, 1 - at / 0.19)
            if at < -0.37:
                release[k, j] = pos.copy()
                angle = 0
            key(part, "location", f, pos)
            key(part, "rotation_euler", f, (0, angle, 0.27 * j if bad else 0))
    fire = 1 - ramp(2, 3.8)
    for j, o in enumerate(flames):
        a = j * 2 * pi / 5
        height = (0.89 + 0.32 * sin(13 * t + j * 2) + 0.16 * cos(8 * t - j)) * fire
        key(
            o,
            "location",
            f,
            (
                X - 0.87 + 0.55 * cos(a),
                -2.08 + 0.39 * sin(a) - 0.048 * j,
                3.26 if fire else -90,
            ),
        )
        key(o, "scale", f, (1.13, 0.9, max(0.001, height * (1.16 if j < 5 else 0.7))))
        key(o, "rotation_euler", f, (0.02, 0.16 * sin(11 * t + j), 0.24 * j))
    camera_move(time, f)


release = {}
for f in range(1, END + 1):
    play(f)
overlay.track(
    plan, {f: {} for f in range(1, END + 1)}, caption_y=0.21, caption_size=0.108
)
for name, solver in contacts.items():
    print(name, solver.samples, "frames at hair contact")
    if solver.samples < 29:
        raise ValueError("Check scratch")
action.flush()
s.frame_set(1)
s["v4_objects"] = len(s.objects)
s["pending_voices"] = sum(not row["recorded"] for row in plan["slots"])
s["music_ready"] = plan["music"]
s.sync_mode = "AUDIO_SYNC"
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
if bpy.data.sounds or bpy.data.libraries:
    raise ValueError("Unexpected linked audio")
scene = out / "Silent.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(scene), compress=True, copy=True)
mix = out / "dialogue.wav"
record = dict(
    visual_standard=eli.STYLE,
    shot=s["shot"],
    frames=END,
    fps=FPS,
    rig_sha256=eli.RIG_SHA,
    scene_sha256=eli.sha(scene),
    pending_voices=s["pending_voices"],
    music=plan["music"],
    mix_sha256=eli.sha(mix) if mix.is_file() else None,
)
(out / "timing.json").write_text(json.dumps(record, indent=2) + "\n")
if mix.is_file():
    s.sequence_editor_create().sequences.new_sound("Audio", str(mix), 1, 1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Episode.blend"), compress=True)
