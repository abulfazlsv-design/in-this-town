"""Offline stages for a connected controller. No credentials enter the bundle."""

import argparse, json, os, subprocess as sp
from decimal import Decimal
from zipfile import ZipFile, ZIP_DEFLATED
from storyboard import D, ROOT, END, LINES
from mix import HOME, assemble, request_plan, MUSIC
import eli


def quote_check(rate, fees, credits, seconds=900):
    # Provider-enforced maximum time includes allocation, checks, download and stop.
    rate, fees, credits = map(Decimal, map(str, (rate, fees, credits)))
    if not (0 < rate and 0 <= fees and 0 < credits <= 500 and 0 < seconds <= 900):
        raise ValueError("Missing or excessive quote")
    total = rate * seconds / 3600 + fees
    if total > 1:
        raise ValueError("RunPod cap exceeded")
    return str(total)


def validate_plan():
    info = json.loads((HOME / "voice-plan.json").read_text())
    if info != request_plan(info["voice_id"]):
        raise ValueError("Check script and voice")
    if eli.sha(HOME / "In-This-Town-Bakgrundsmusik.wav") != MUSIC:
        raise ValueError("Music mismatch")
    eli.rig_source()
    return info


def make_bundle(work, archive, *, episode="forgotten"):
    if episode not in ("forgotten", "fluffy"):
        raise ValueError(episode)
    record = json.loads((work / "timing.json").read_text())
    if (
        record["pending_voices"] != 0
        or record["music"] is not True
        or record["shot"] != episode
        or record["frames"] != (1500 if episode == "fluffy" else END)
        or record["rig_sha256"] != eli.RIG_SHA
        or record["mix_sha256"] != eli.sha(work / "dialogue.wav")
    ):
        raise ValueError("Incomplete master")
    eli.check_scene_file(work / "Silent.blend")
    # Deliberately exclude raw takes, accounts, original music and old episodes.
    paths = [
        *sorted((ROOT / "dialogue").glob("*.py")),
        ROOT / "dialogue/presets.json",
        ROOT / "docker/__init__.py",
        ROOT / "docker/pod.py",
        ROOT / "docker/vault.py",
        ROOT / "shots" / episode / "run.py",
        eli.rig_source(),
        ROOT / "assets/Eli-Poppins-OFL.txt",
        work / "Silent.blend",
        work / "timing.json",
        work / "dialogue.wav",
    ]
    with ZipFile(archive, "x", ZIP_DEFLATED, compresslevel=2) as z:
        for path in paths:
            z.write(path, str(path.relative_to(ROOT)))
    with ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError("Invalid transfer")
    print(archive, eli.sha(archive))


def finalize():
    validate_plan()
    work = HOME / "master"
    if not all((HOME / "voices" / (n + ".json")).is_file() for n, *_ in LINES):
        raise ValueError("Need nine timestamp responses before preparing GPU package")
    # Keep a failed take for inspection. Never request another generation here.
    if not work.exists():
        assemble("master", False)
    if not (work / "audio.json").is_file():
        raise ValueError("Incomplete master")

    def blender(source, script, *args):
        sp.run(
            [
                "blender",
                "-b",
                "-Y",
                str(source),
                "--python-exit-code",
                "1",
                "-P",
                str(D / script),
                *args,
            ],
            check=True,
        )

    if not (work / "Silent.blend").exists():
        blender(eli.rig_source(), "build.py", "--", str(work))
    blender(work / "Silent.blend", "check.py")
    make_bundle(work, HOME / "Forgotten-GPU.zip")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["prepare", "quote", "check"])
    parser.add_argument("--usd-hour")
    parser.add_argument("--other-usd")
    parser.add_argument("--credits")
    args = parser.parse_args()
    if args.action == "prepare":
        finalize()
    else:
        info = validate_plan()
        print("Characters", info["characters"], "one take per line", len(info["clips"]))
        if args.action == "quote":
            print(
                "15 min total USD <=",
                quote_check(args.usd_hour, args.other_usd, args.credits),
            )
