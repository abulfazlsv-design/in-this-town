"""Private offline audio assembly. No voice synthesis, web calls or stretching."""

from pathlib import Path
import sys, os, math, csv, json, random, subprocess as sp, shutil, wave, hashlib
from array import array
import script


D = Path(__file__).resolve().parent
ROOT = D.parents[2]
RATE = 48000


def timecode(t):
    return f"{int(t // 60):02}:{t % 60:05.2f}"


def list_files():
    with (D / "recordings.csv").open("w", encoding="utf-8-sig", newline="") as h:
        w = csv.writer(h, delimiter=";", lineterminator="\n")
        w.writerow(["Filnamn", "Roll", "Från", "Till", "Sekunder", "Exakt text"])
        for k, a, b, r, t in script.LINES:
            w.writerow(
                [
                    k + ".wav",
                    "in this town"
                    if r == "Narrator"
                    else "Friend (Jay)"
                    if r == "Jay"
                    else r,
                    timecode(a),
                    timecode(b),
                    f"{b - a:.2f}",
                    t,
                ]
            )


def decode(p):
    return array(
        "f",
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-f",
                "f32le",
                "-ac",
                "1",
                "-ar",
                str(RATE),
                "-",
            ]
        ),
    )


def analyse(row, src, work):
    text = work / (src.stem + ".txt")
    text.write_text(row["text"])
    target = work / (src.stem + ".json")
    exe = (
        shutil.which("rhubarb")
        or ROOT / "local/tools/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb"
    )
    sp.run(
        [
            str(exe),
            "-q",
            "--threads",
            "2",
            "-d",
            str(text),
            "--extendedShapes",
            "GHX",
            "-f",
            "json",
            "-o",
            str(target),
            str(src),
        ],
        check=True,
    )
    cues = json.loads(target.read_text())["mouthCues"]
    if not any(c["value"] != "X" for c in cues):
        raise ValueError(src.name)
    return cues


def pause_gate(cues, voice):
    # A sustained Rhubarb vowel can bridge a real pause. Rest in intervals
    # below -46 dB relative to peak for >= 60 ms, keeping 10 ms at each edge.
    threshold = max(map(abs, voice)) * 0.005
    width = RATE // 100
    quiet = [
        max(map(abs, voice[i : i + width])) < threshold
        for i in range(0, len(voice), width)
    ]
    first = None
    for i, low in enumerate(quiet + [False]):
        if low and first is None:
            first = i
        if low or first is None:
            continue
        if i - first >= 6:
            lo, hi = (first + 1) / 100, (i - 1) / 100
            new = []
            for cue in cues:
                a, b = cue["start"], cue["end"]
                if b <= lo or a >= hi or cue["value"] == "X":
                    new.append(cue)
                    continue
                if a < lo:
                    new.append(dict(cue, end=lo))
                new.append(dict(start=max(a, lo), end=min(b, hi), value="X"))
                if b > hi:
                    new.append(dict(cue, start=hi))
            cues = new
        first = None
    return cues


def assemble(work):
    os.umask(0o077)
    work.mkdir(parents=True, exist_ok=True)
    if (work / "Silent.blend").exists():
        raise ValueError("Choose a new take")
    src = ROOT / "local/words/master/dialogue.wav"
    if (
        hashlib.sha256(src.read_bytes()).hexdigest()
        != json.loads((D.parent / "timing.json").read_text())["mix_sha256"]
    ):
        raise ValueError("Check opening audio")
    mix = decode(src)
    assert len(mix) == 15 * RATE
    mix.extend(array("f", [0]) * (RATE * 105))
    takes = ROOT / "local/feature/voices"
    rows = script.slots()
    events = {
        "Crowd": json.loads((ROOT / "local/words/master/plan.json").read_text())["meme"]
    }
    for row in rows:
        path = takes / row["file"]
        variants = [p for p in (path, path.with_suffix(".mp3")) if p.is_file()]
        if len(variants) > 1:
            raise ValueError(f"Multiple takes for {path.stem}")
        row["recorded"] = bool(variants)
        row["onsets"] = script.provisional(row)
        if row["recorded"]:
            path = variants[0]
            cue = json.loads(path.with_suffix(".json").read_text())
            if (
                cue.get("sha256")
                and hashlib.sha256(path.read_bytes()).hexdigest() != cue["sha256"]
            ):
                raise ValueError("Stale word marks")
            times = cue["seconds"]
            voice = decode(path)
            if (
                len(times) != len(row["text"].split())
                or min(times) < 0
                or max(times) >= len(voice) / RATE
                or len(voice) > round((row["end"] - row["start"]) * RATE)
            ):
                raise ValueError(f"Check word starts and length for {path.name}")
            row["onsets"] = [script.frame(row["start"] + t) for t in times]
            if any(a >= b for a, b in zip(row["onsets"], row["onsets"][1:])):
                raise ValueError("Onsets must increase")
            at = round(row["start"] * RATE)
            # Constant gain per take preserves the original phrasing and dynamics.
            rms = math.sqrt(sum(v * v for v in voice) / len(voice))
            if rms < 1e-5:
                raise ValueError(f"Silent recording: {path.name}")
            gain = min(0.83 / max(map(abs, voice)), 10 ** (-19.8 / 20) / rms)
            row["gain_db"] = round(20 * math.log10(gain), 3)
            mix[at : at + len(voice)] = array("f", (v * gain for v in voice))
            if row["role"] != "Narrator":
                row["speaker"] = row["role"]
                # Give Rhubarb PCM from the very samples used in the mix, including
                # any internal silences, with no MP3 decoder delay or retiming.
                pcm = work / (path.stem + ".wav")
                sp.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-nostdin",
                        "-y",
                        "-f",
                        "f32le",
                        "-ar",
                        str(RATE),
                        "-ac",
                        "1",
                        "-i",
                        "-",
                        "-c:a",
                        "pcm_s16le",
                        str(pcm),
                    ],
                    input=voice.tobytes(),
                    check=True,
                )
                row["mouth"] = pause_gate(analyse(row, pcm, work), voice)
        if row["role"] != "Narrator":
            events.setdefault(row["role"], []).extend(row["onsets"])
    rng = random.Random(809)
    fx = []

    def hit(t, what, hz, duration, level, noise=0.3):
        fx.append([round(t, 4), what])
        a = round(t * RATE)
        for j in range(min(round(duration * RATE), len(mix) - a)):
            u = j / (duration * RATE)
            value = math.sin(math.tau * hz * j / RATE * (1 - 0.35 * u)) * (
                1 - noise
            ) + noise * rng.uniform(-1, 1)
            mix[a + j] += level * min(1, j / 104) * math.exp(-5 * u) * value

    for t, what, hz, dur in [
        (21.54, "tray", 490, 0.13),
        (22.82, "nod", 247, 0.12),
        (23.24, "nod", 260, 0.11),
        (25.3, "chalk", 1630, 0.32),
        (27.5, "desk", 144, 0.2),
        (31.66, "phone", 1140, 0.28),
        (31.82, "phone", 1430, 0.37),
        (41.65, "doors", 365, 0.62),
        (44.19, "monitor", 856, 0.23),
        (49.55, "monitor", 856, 0.23),
        (54.18, "relay", 71, 0.33),
        (62.68, "folder", 230, 0.57),
        (68.01, "pulse", 65, 0.58),
        (72.75, "transfer", 531, 0.65),
        (75.6, "paper", 260, 0.51),
        (79.18, "kick", 89, 0.34),
        (84.3, "doors", 270, 0.44),
        (87.5, "selector", 970, 0.2),
        (90.42, "switch", 280, 0.16),
        (90.7, "pulse", 98, 0.65),
        (97.16, "cloth", 205, 0.42),
        (105.12, "door", 110, 0.3),
        (109.8, "switch", 430, 0.15),
        (110.5, "pulse", 102, 0.67),
        (112.35, "zoom", 168, 0.24),
        (119.72, "cut", 465, 0.22),
    ]:
        hit(
            t,
            what,
            hz,
            dur,
            0.13,
            0.9 if what in ("chalk", "paper", "folder", "cloth", "doors") else 0.12,
        )
    for start, steps, dt in [
        (35.9, 25, 0.22),
        (41.62, 9, 0.24),
        (84.58, 7, 2.77 / 7),
        (105.18, 7, 1.43 / 7),
    ]:
        for i in range(steps):
            hit(start + i * dt, "step", 109 + (i % 2) * 18, 0.126, 0.097, 0.48)
    if max(map(abs, mix)) >= 1:
        raise ValueError("Mix clips. Adjust voice headroom.")
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "f32le",
            "-ar",
            "48000",
            "-ac",
            "1",
            "-i",
            "-",
            "-c:a",
            "pcm_f32le",
            str(work / "dialogue.wav"),
        ],
        input=mix.tobytes(),
        check=True,
    )
    (work / "audio.json").write_text(
        json.dumps(dict(events=events, slots=rows, effects=sorted(fx)), indent=2)
    )
    print(
        sum(not r["recorded"] for r in rows),
        "pending voices",
        len(mix),
        "samples",
        len(fx),
        "additional effects",
    )


if __name__ == "__main__":
    if sys.argv[1] == "--list":
        list_files()
    elif sys.argv[1].isidentifier():
        assemble(ROOT / "local/feature" / sys.argv[1])
    else:
        raise ValueError("Specify a new private take name")
