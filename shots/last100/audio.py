"""Offline-only. Keep sources and derived data under local/, never in the checkout's public assets."""

import json
import math
import os
import random
import shutil
import subprocess as sp
import wave
from array import array
from pathlib import Path
import story

ROOT = Path(__file__).resolve().parents[2]
import sys

sys.path.insert(0, str(ROOT / "dialogue"))
import eli

CLEAN = "213391a7b81a490b9d02e200322a976865826e9b6a0ee586618ab9d37c2ff1d3"
BASE = ROOT / "local/words"
RATE = 48000


def rhubarb(file, work):
    tool = (
        shutil.which("rhubarb")
        or ROOT / "local/tools/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb"
    )
    (work / "script.txt").write_text(story.MEME)
    sp.run(
        [
            str(tool),
            "-q",
            "--threads",
            "2",
            "-r",
            "pocketSphinx",
            "-d",
            str(work / "script.txt"),
            "--extendedShapes",
            "GHX",
            "-f",
            "json",
            "-o",
            str(work / "mouth.json"),
            str(file),
        ],
        check=True,
    )
    cues = json.loads((work / "mouth.json").read_text())["mouthCues"]
    if not any(c["value"] != "X" for c in cues):
        raise ValueError("No speech detected")
    # First syllable is already in progress on the first frame, which
    # PocketSphinx labelled as silence. Correct closures on this take only.
    if eli.sha(file) == CLEAN:
        cues = [
            dict(start=0, end=0.105, value="D"),
            dict(start=0.105, end=0.206, value="A"),
            dict(start=0.206, end=0.27, value="G"),
        ] + [c for c in cues if c["start"] >= 0.27]
        cues = [c for c in cues if c["end"] <= 2.16 or c["start"] >= 2.30] + [
            dict(start=2.16, end=2.25, value="X"),
            dict(start=2.25, end=2.30, value="A"),
        ]
        cues.sort(key=lambda c: c["start"])
    return cues


def effects(plan, path):
    # Short, original percussive transients only. No music or generated voices.
    rng = random.Random(274)
    sound = array("h", [0]) * (15 * RATE)
    for f, level, dur, pitch in [(i, 0.065, 0.044, 710) for i in plan["meme"]] + [
        (plan["impact"], 0.51, 0.28, 117),
        (plan["impact"] + 5, 0.13, 0.115, 196),
        (plan["reveal"], 0.24, 0.19, 164),
    ]:
        pos = (f - 1) * 1600
        for j in range(min(int(RATE * dur), len(sound) - pos)):
            t = j / RATE
            u = t / dur
            hit = math.sin(math.tau * pitch * t * (1 - 0.41 * u)) + 0.48 * rng.uniform(
                -1, 1
            ) * math.exp(-13 * u)
            sound[pos + j] += round(
                27000 * level * hit * min(1, t * 900) * math.exp(-6 * u)
            )
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", ""))
        w.writeframes(sound.tobytes())


def duration(file):
    return float(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(file),
            ]
        )
    )


def prepare(folder):
    os.umask(0o077)
    work = BASE / folder
    work.mkdir(parents=True, exist_ok=False)
    timings = BASE / "words.json"
    marks = json.loads(timings.read_text()) if timings.exists() else {}
    meme = BASE / "Favela-renare.wav"
    narration = BASE / "narration.mp3"
    plan = story.schedule(marks.get("meme"), marks.get("narration"))
    tracks = []
    if meme.exists():
        if duration(meme) > 5:
            raise ValueError("Original exceeds five seconds. Do not truncate.")
        plan["mouth"] = rhubarb(meme, work)
        tracks.append((meme, 0))
    if narration.exists():
        if marks.get("voice") != story.VOICE or marks.get("text") != story.NARRATION:
            raise ValueError("Require confirmed ElevenLabs voice and exact text")
        if duration(narration) > 10:
            raise ValueError("Narration exceeds ten seconds")
        tracks.append((narration, 5000))
    effects(plan, work / "effects.wav")
    plan["draft"] = len(tracks) != 2 or not all(
        marks.get(k) for k in ("meme", "narration")
    )
    plan["tracks"] = [p.name for p, _ in tracks]
    # Do not time-stretch, gate, normalize or clip either source.
    if tracks:
        cmd = ["ffmpeg", "-v", "error", "-n", "-i", str(work / "effects.wav")]
        graph = ""
        inputs = "[0:a]"
        for i, (p, delay) in enumerate(tracks, 1):
            cmd += ["-i", str(p)]
            graph += f"[{i}:a]aformat=sample_fmts=fltp:sample_rates=48000,adelay={delay}:all=1[a{i}];"
            inputs += f"[a{i}]"
        graph += inputs + f"amix=inputs={len(tracks) + 1}:normalize=0:duration=first"
        sp.run(
            cmd
            + [
                "-filter_complex",
                graph,
                "-ar",
                "48000",
                "-c:a",
                "pcm_f32le",
                str(work / "dialogue.wav"),
            ],
            check=True,
        )
    else:
        shutil.copyfile(work / "effects.wav", work / "dialogue.wav")
    (work / "plan.json").write_text(json.dumps(plan, indent=2))
    print("Private timeline", work, "draft", plan["draft"])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("take")
    arg = parser.parse_args().take
    if not arg.isidentifier():
        parser.error("Use a new simple take name")
    prepare(arg)
