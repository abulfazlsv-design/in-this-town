"""Kör i Blender med assets/Town-2.blend som indata."""

import sys, json
from pathlib import Path
from math import sin, pi, ceil
from mathutils import Vector
import bpy as b

sys.path.insert(0, str(Path(__file__).parent))
from performance import rig, keys, Eyes, smooth, bump
from facial import Mouth, MOODS
from timeline import envelope, line_at, mouth_at

out = Path(sys.argv[-2]).resolve()
preset = json.loads(Path(__file__).with_name("presets.json").read_text())[sys.argv[-1]]
data = json.loads((out / "timing.json").read_text())
lines = data["lines"]
sc = b.context.scene
cam = sc.camera
fps = preset["fps"]
audio = out / "dialogue.wav"
levels = envelope(audio, fps)
sc.frame_start = 1
sc.frame_end = len(levels)
sc.render.fps = fps
sc.render.resolution_percentage = 100
sc.render.resolution_x = preset["width"]
sc.render.resolution_y = preset["height"]
sc.cycles.samples = preset["samples"]
sc.cycles.max_bounces = preset["bounces"]
sc.render.use_persistent_data = True
if "tuning" in preset:
    from render_tuning import tune

    tune(sc, preset["tuning"])
sc.render.use_sequencer = False
sc.render.filepath = "//frames/"
# Avlägsna endast den fristående rekvisitan i denna kopia.
(prop,) = [
    o
    for o in sc.objects
    if not o.parent and o.type == "EMPTY" and o.name not in ("Kim", "Rio")
]
for obj in [*prop.children_recursive, prop]:
    b.data.objects.remove(obj, do_unlink=True)
cast = {name: rig(name) for name in ("Kim", "Rio")}
eyes = {name: Eyes(r[2]) for name, r in cast.items()}
mouths = {name: Mouth(r[2], name) for name, r in cast.items()}


def shot(line, t, f):
    direction = -1 if line["speaker"] == "Kim" else 1
    age = t - line["start"]
    u = smooth(age, -0.1, line["end"] - line["start"] + 0.18)
    mode = line.get("shot", "single")
    if mode == "pair":
        location = (1.1 - 1.6 * u, -11.75 + 0.76 * u, 5.25 - 0.52 * u)
        target = (0.13 * direction, 0, 3.83)
        lens = 36
        roll = 0.031 - 0.046 * u
    elif mode == "single" or mode == "reveal" and t < line["end"] + 0.035:
        location = (direction * (0.37 + 0.44 * u), -8.47 + 1.10 * u, 5.03 - 0.36 * u)
        target = (
            (direction * 1.50, 0, 4.27)
            if preset["height"] > preset["width"]
            else (direction * 0.45, 0, 4.18)
        )
        lens = 46 + u * 3
        roll = direction * (0.052 - 0.08 * u)
    else:
        v = smooth(t, line["end"], line["end"] + 0.72)
        location = (-0.95 + 0.62 * v, -11.81 + 0.29 * v, 5.15)
        target = (0.06, 0, 3.79)
        lens = 37 + 1.9 * v
        roll = -0.022
    cam.location = location
    axis = Vector(target) - cam.location
    cam.rotation_euler = axis.to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler.rotate_axis("Z", roll)
    cam.data.lens = lens if preset["height"] > preset["width"] else lens * 0.73
    cam.data.dof.focus_distance = axis.length
    keys(f, cam, "location", "rotation_euler")
    keys(f, cam.data, "lens", "dof.focus_distance")
    return (id(line), mode == "reveal" and t >= line["end"] + 0.035)


def act(name, t, f):
    root, body, head, arms, legs = cast[name]
    d = -1 if name == "Kim" else 1
    root.location = (d * 1.78, d * 0.12, 0)
    root.rotation_euler.z = -d * 0.56
    for leg in legs:
        leg.rotation_euler = (0, 0, 0)
    breathing = sin(4.3 * t + d)
    ask = boast = lean = shrug = notice = nod = blush = late = 0
    mouth = {}
    expression = list(MOODS["calm"])
    for line in lines:
        start, end = line["start"], line["end"]
        u = t - start
        span = end - start
        if not -0.58 < u < span + 1.25:
            continue
        if line["speaker"] == name:
            if start <= t < end:
                mouth = mouth_at(line, t)
            mag = smooth(t, start - 0.18, start + 0.095) * (
                1 - smooth(t, end - 0.045, end + 0.32)
            )
            pose = MOODS[line.get("emotion", "calm")]
            gesture = line.get("gesture", "ask")
            if gesture == "ask":
                ask += mag
            if gesture == "boast":
                boast += mag
            if gesture == "lean":
                lean += mag
            if gesture == "shrug":
                shrug += mag
            nod += 0.15 * bump(u, span * 0.38, 0.163) - 0.09 * bump(
                u, span * 0.68, 0.19
            )
            late += bump(u, span + 0.11, 0.24)
        else:
            reaction = line.get(
                "reaction",
                {
                    "ask": "curious",
                    "boast": "doubt",
                    "lean": "sheepish",
                    "shrug": "surprise",
                }.get(line.get("gesture"), "calm"),
            )
            mag = smooth(u, span * 0.51, span * 0.88) * (
                1 - smooth(t, end + 0.27, end + 0.83)
            )
            pose = MOODS[reaction]
            notice += mag
            blush += mag * (reaction == "sheepish")
        expression = [v + (w - v) * mag for v, w in zip(expression, pose)]
    open_eye, lift, tilt, asym, angle = expression
    # Ögonrörelse leder huvudvändningen mot kameran vid slutpoängen.
    last = lines[-1]
    aside = (
        smooth(t, last["end"] + 0.16, last["end"] + 0.46)
        if last.get("shot") == "reveal"
        else 0
    )
    blink = max(
        bump(t, x, 0.088)
        for x in ([1.54, 3.23, 4.67] if d < 0 else [0.84, 2.47, 3.24, 4.51])
    )
    if t > 5:
        blink = max(blink, bump((t + 1.1 * d) % 3.56, 1.9, 0.083))
    eyes[name].act(
        f,
        -d * (0.059 - 0.054 * aside),
        0.014 * breathing - 0.043 * blush + 0.038 * boast,
        open_eye * (1 - 0.955 * blink),
        lift - 0.07 * blink,
        tilt + 0.23 * blink,
        asym,
    )
    mouths[name].set(f, mouth, levels[f - 1])
    body.location.z = (
        2.04 + 0.026 * breathing + 0.095 * shrug + 0.06 * boast - 0.048 * late
    )
    body.rotation_euler = (
        0.035 * breathing + 0.16 * lean - 0.13 * boast + 0.05 * ask,
        -d * (0.12 * lean + 0.051 * ask - 0.093 * notice),
        d * (0.06 * ask + 0.15 * aside - 0.14 * lean),
    )
    head.rotation_euler = (
        nod - 0.036 * breathing + 0.13 * blush - 0.115 * boast - 0.09 * notice,
        d * (angle + 0.07 * late),
        d * (0.18 + 0.04 * breathing + 0.22 * aside + 0.055 * shrug - 0.09 * notice),
    )
    inside, outside = arms[int(d < 0)], arms[int(d > 0)]
    inside.rotation_euler = (
        -0.15
        - 0.08 * breathing
        - 1.22 * ask
        - 0.84 * lean
        - 0.96 * boast
        - 0.43 * shrug
        - 0.35 * notice,
        d * (0.14 + 0.26 * ask + 0.43 * lean + 0.16 * boast + 1.15 * shrug),
        d * 0.34 * ask,
    )
    outside.rotation_euler = (
        -0.14 + 0.08 * breathing - 0.55 * shrug - 0.38 * notice + 0.13 * late,
        -d
        * (
            0.18
            + 0.45 * ask
            + 1.72 * boast
            + 0.28 * lean
            + 1.67 * shrug
            + 0.8 * blush
            + 0.25 * late
        ),
        -d * 0.14 * shrug,
    )
    keys(f, body, "location", "rotation_euler")
    for o in [head, *arms]:
        keys(f, o, "rotation_euler")


festival = None
if data.get('cinema'):
    from festival import Festival
    festival = Festival(sc, data, cast, out)

prev = None
cuts = []
for f in range(1, len(levels) + 1):
    t = (f - 0.5) / fps
    for name in cast:
        act(name, t, f)
    line = line_at(lines, t)
    if festival:
        festival.pose(t, f, eyes)
        current = festival.camera(t, f)
    else:
        current = shot(line, t, f)
    if current != prev:
        if prev:
            cuts.append([f - 1, f - 1])
        sc.timeline_markers.new(current[0] if festival else ("Reaktion" if current[1] else line["speaker"]), frame=f)
    prev = current
(out / "cuts.json").write_text(json.dumps({"planned": cuts}))
sc.frame_set(1)
strip = sc.sequence_editor_create().sequences.new_sound("Dialogue", str(audio), 1, 1)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(out / "Dialogue.blend"), compress=True)
