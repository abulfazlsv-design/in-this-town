"""Lokal produktion. Inga nätverksanrop."""

import argparse
import json
import random
import subprocess as sp
from pathlib import Path
from math import ceil, isfinite

ROOT = Path(__file__).resolve().parent
FPS = 30


def story(topic, seed):
    rng = random.Random(seed)
    rule, twist = rng.choice(
        [
            (
                "började tiden gå baklänges",
                "Min klocka visade i morgon. Jag hade redan varit här!",
            ),
            (
                "försvann allas skuggor",
                "Bakom mig stod min skugga och väntade på bussen!",
            ),
            ("blev hela stan knäpptyst", "Min egen röst ropade inifrån brevlådan!"),
        ]
    )
    place = rng.choice(["torget", "stationen", "skolan"])
    lines = [
        f"Stopp! När jag rörde vid {topic} {rule}!",
        f"Jag skyndade mot {place}. Någon följde efter mig.",
        "Jag stannade. Stegen fortsatte.",
        twist,
    ]
    return dict(
        hero="Lo",
        jacket="00A99D",
        voice=None,
        timing=None,
        memes=[],
        scenes=[
            dict(
                text=line,
                seconds=round(1 + len(line.split()) / 2.7, 2),
                action=a,
                shot=s,
                face=f,
            )
            for line, a, s, f in zip(
                lines,
                ["jump", "walk", "point", "wave"],
                ["push", "track", "close", "orbit"],
                ["shock", "worry", "shock", "happy"],
            )
        ],
    )


def cues(data):
    if "mouthCues" in data:
        return [(c["start"], c["end"], c["value"]) for c in data["mouthCues"]]
    a = data.get("alignment", data)

    def shape(char):
        for letters, key in [
            ("bmp", "A"),
            ("fv", "G"),
            ("aä", "D"),
            ("oå", "E"),
            ("uyö", "F"),
            ("eié", "C"),
            ("l", "H"),
        ]:
            if char.lower() in letters:
                return key
        return "B" if char.isalpha() else "X"

    return [
        (s, e, shape(c))
        for c, s, e in zip(
            a["characters"],
            a["character_start_times_seconds"],
            a["character_end_times_seconds"],
            strict=True,
        )
    ]


def prepare(p, base):
    def asset(name):
        path = (base / name).resolve(strict=True)
        if not path.is_relative_to(base.resolve()) or not path.is_file():
            raise ValueError(name)
        return str(path)

    total = 0
    for scene in p["scenes"]:
        if (
            scene["seconds"] <= 0
            or scene["action"] not in ["jump", "walk", "point", "wave"]
            or scene["shot"] not in ["push", "track", "close", "orbit"]
            or scene["face"] not in ["shock", "worry", "happy"]
        ):
            raise ValueError(scene)
        total += scene["seconds"]
    p["mouth"] = (
        cues(json.loads(Path(asset(p["timing"])).read_text())) if p["timing"] else []
    )
    last = 0
    for s, e, v in p["mouth"]:
        if not (last <= s < e <= total and v in list("ABCDEFGHX")):
            raise ValueError((s, e, v))
        last = e
    last = 0
    for m in sorted(p["memes"], key=lambda x: x["start"]):
        if not last <= m["start"] < m["end"] <= total:
            raise ValueError(m)
        last = m["end"]
        m["file"] = asset(m["file"])
    if p["voice"]:
        p["voice"] = asset(p["voice"])
        duration = float(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "csv=p=0",
                    p["voice"],
                ]
            )
        )
        if not isfinite(duration) or duration > total + 1 / FPS or not p["mouth"]:
            raise ValueError("Kontrollera röstens längd och ange tidsdata för munnen.")
    p["frames"] = ceil(total * FPS)
    if not p["frames"]:
        raise ValueError("Tomt manus")
    return p


def edit(folder, n, voice, size=(1080, 1920)):
    filters = [f"scale={size[0]}:{size[1]}", "setsar=1"]
    if size == (360, 640):
        # Rumslig brusreducering för snabbtest med få Cycles-samplingar.
        filters.append("nlmeans=s=4:p=5:r=9")
    filters.append("format=yuv420p")
    cmd = [
        "ffmpeg",
        "-n",
        "-framerate",
        str(FPS),
        "-start_number",
        "1",
        "-i",
        str(folder / "%05d.png"),
    ]
    if voice:
        cmd += [
            "-i",
            voice,
            "-map",
            "0:v",
            "-map",
            "1:a:0",
            "-af",
            "apad",
            "-c:a",
            "aac",
        ]
    return cmd + [
        "-t",
        str(n / FPS),
        "-vf",
        ",".join(filters),
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-movflags",
        "+faststart",
        str(folder / "film.mp4"),
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["story", "still", "film", "walktest", "board"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--topic", default="den röda knappen")
    parser.add_argument("--seed", type=int, default=5)
    parser.add_argument("--frame", type=int, default=1)
    args = parser.parse_args()
    base = args.folder.resolve()
    base.mkdir(exist_ok=True, parents=True)
    file = base / "story.json"
    if args.mode == "story":
        with file.open("x") as out:
            json.dump(story(args.topic, args.seed), out, indent=2, ensure_ascii=False)
        return
    if args.mode == "board":
        folder = base / "board"
        folder.mkdir()
        job = folder / "job.json"
        job.write_text(
            json.dumps(
                dict(board=True, frames=57, memes=[], size=[540, 960], samples=30)
            )
        )
        for index, frame in enumerate((10, 26, 45), 1):
            sp.run(
                [
                    "blender",
                    "-b",
                    "--factory-startup",
                    "--python-exit-code",
                    "1",
                    "-P",
                    str(ROOT / "board.py"),
                    "--",
                    str(job),
                    str(frame),
                ],
                check=True,
            )
            sp.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-n",
                    "-i",
                    str(folder / f"preview-{index}.png"),
                    "-vf",
                    "nlmeans=s=5:p=5:r=11,eq=saturation=1.09",
                    "-frames:v",
                    "1",
                    str(folder / f"Town-{index}.png"),
                ],
                check=True,
            )
        return
    test = args.mode == "walktest"
    if test:
        plan = story(args.topic, args.seed)
        plan["scenes"] = [
            dict(seconds=3, action="walk", shot="track", face="happy", text="")
        ]
        plan["size"] = [360, 640]
        plan["draft"] = True
    else:
        plan = json.loads(file.read_text())
    p = prepare(plan, base)
    if not 1 <= args.frame <= p["frames"]:
        parser.error("Bildrutan ligger utanför manuset")
    for cmd, version in [
        (["blender", "--version"], "Blender 4.3.2"),
        (["ffmpeg", "-version"], "ffmpeg version 7.1.5"),
    ]:
        if not sp.check_output(cmd, text=True).startswith(version):
            raise RuntimeError(version)
    folder = (
        base / {"film": "frames", "walktest": "walktest", "still": "preview"}[args.mode]
    )
    folder.mkdir(exist_ok=args.mode == "still")
    job = folder / "job.json"
    job.write_text(json.dumps(p))
    sp.run(
        [
            "blender",
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            str(ROOT / "scene.py"),
            "--",
            str(job),
            str(args.frame if args.mode == "still" else 0),
        ],
        check=True,
    )
    if args.mode in ("film", "walktest"):
        cmd = edit(folder, p["frames"], p["voice"], p.get("size", (1080, 1920)))
        sp.run(cmd, check=True)


if __name__ == "__main__":
    main()
