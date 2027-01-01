"""Private, offline Fluffy mix. Use the existing timestamp and Rhubarb importer."""

import csv, json, sys, subprocess as sp
from pathlib import Path
from array import array

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
sys.path.insert(0, str(D.parent / "forgotten"))
from mix import voice_clip, save, RATE
from script import frame, provisional
import eli

HOME = ROOT / "local/fluffy"
SOURCES = {
    "Me-Fluffy.wav": "d581abde6486e2ef0e937a1fc6b84991526c78b81b8834b38af01537182703e3",
    "Rhubarb.json": "0107a25403f4334c0a062ac21cc41496646a5f6cb077024512410ab88fe1cc3d",
    "Island-Pocket.flac": "d58c9dc86ac80e5632337b3a4f477c4256d906d7bd2f371201ac27c02a6b8a06",
    "Foley.flac": "fed7192a013597f5fedad3e67669704d17f12d6ee7663a10ec86df76f02c6328",
}
ROLES = dict(MOM="Mother", ELI="Eli", TOWNSPERSON="Bea", NARRATOR="Narrator")


def lines():
    with (D / "Cues.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    if (
        eli.sha(D / "Script.txt")
        != "9d0c812025d6c526c2f6ebaf8f618a736ff71c5e94cd8558267bedea06a4763e"
        or [r["role"] + ": " + r["text"] for r in rows]
        != (D / "Script.txt").read_text().splitlines()
    ):
        raise ValueError("Script changed")
    for r in rows:
        if r["role"] in ROLES:
            role = ROLES[r["role"]]
            yield dict(
                file=r["id"] + "_" + role,
                role=role,
                speaker=role,
                text=r["text"],
                start=(int(r["first_frame"]) - 1) / 30,
                end=int(r["last_frame"]) / 30,
                recorded=False,
            )


def prepare(master):
    slots = list(lines())
    for name, h in SOURCES.items():
        if eli.sha(HOME / name) != h:
            raise ValueError(name)
    if master:
        missing = [
            r["file"]
            for r in slots
            if not (HOME / "voices" / (r["file"] + ".json")).is_file()
        ]
        if missing:
            raise ValueError("Missing timestamp responses: " + ", ".join(missing))
    work = HOME / ("master" if master else "animation")
    work.mkdir(mode=0o700, exist_ok=False)
    voice = array("f", [0]) * (50 * RATE)
    for r in slots:
        r["onsets"] = provisional(r)
        if master:
            i, pcm = voice_clip(work, r, HOME / "voices" / (r["file"] + ".json"))
            voice[i : i + len(pcm)] = pcm
    save(work / "speech.wav", voice)
    # All three supplied tracks remain separate until this step. No time filters on the meme.
    command = ["ffmpeg", "-v", "error", "-nostdin"]
    for p in (
        HOME / "Island-Pocket.flac",
        HOME / "Foley.flac",
        HOME / "Me-Fluffy.wav",
        work / "speech.wav",
    ):
        command += ["-i", str(p)]
    filters = ";".join(
        [
            "[0:a]volume=0.46[m]",
            "[1:a]volume=0.60[s]",
            "[2:a]aresample=48000,adelay=96000S:all=1[h]",
            "[3:a]pan=stereo|c0=c0|c1=c0[v]",
            "[m][s][h][v]amix=inputs=4:normalize=0:duration=first,alimiter=limit=0.96:level=false:latency=true,apad,atrim=end_sample=2400000",
        ]
    )
    sp.run(
        command
        + [
            "-filter_complex",
            filters,
            "-ac",
            "2",
            "-ar",
            "48000",
            str(work / "dialogue.wav"),
        ],
        check=True,
    )
    data = dict(
        slots=slots,
        events={},
        music=True,
        hamster=json.loads((HOME / "Rhubarb.json").read_text())["mouthCues"],
    )
    (work / "audio.json").write_text(json.dumps(data, indent=2))
    return work


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["animation", "master"])
    print(prepare(p.parse_args().stage == "master"))
