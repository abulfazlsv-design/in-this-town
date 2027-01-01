"""Private, offline import of nine ElevenLabs timestamp responses. No API calls."""

import argparse, base64, hashlib, json, os, random, math, subprocess, wave
from array import array
from pathlib import Path
from storyboard import guide, frame, ROOT
from soundtrack import RATE, decode, analyse, pause_gate

VOICE_HASH = "dfc44f1c193f69e5e720cfccbcbd8d311f44352c0a075de1769cbd3539f34d33"
MUSIC = "5a666a45a88956db2e0eeea5e8ccce56d9a52b19e26b8a66f02286f6b00494f2"
HOME = ROOT / "local/forgotten"
TOTAL = 40 * RATE


def verified_voice(value):
    if hashlib.sha256(value.encode()).hexdigest() != VOICE_HASH:
        raise ValueError("Wrong voice ID")
    return value


def request_plan(voice_id):
    clips = []
    for row in guide()["slots"]:
        name = row["file"]
        clips.append(
            dict(
                file=name + ".json",
                speaker=row["role"],
                start=row["start"],
                stop=row["end"],
                text=row["text"],
                speed=(
                    1.18
                    if name == "03_monday"
                    else 1.08 if row["role"] == "Narrator" else 1.0
                ),
                generations_count=1,
            )
        )
    return dict(
        voice_name="In This Town",
        voice_id=verified_voice(voice_id),
        credits_limit=500,
        runpod_usd_limit=1,
        characters=sum(len(c["text"]) for c in clips),
        clips=clips,
    )


def save(path, data):
    if max(map(abs, data)) > 1:
        raise ValueError("Clipping")
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", ""))
        w.writeframes(array("h", (round(32767 * x) for x in data)).tobytes())


def timing(row, alignment):
    text = "".join(alignment["characters"])
    times = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    if (
        text != row["text"]
        or len(times) != len(text)
        or len(ends) != len(text)
        or any(not 0 <= a <= b for a, b in zip(times, ends))
        or any(a > b for a, b in zip(times, times[1:]))
    ):
        raise ValueError("Check original character alignment for " + row["file"])
    return [
        times[i]
        for i, c in enumerate(text)
        if i == 0 or text[i - 1].isspace() and not c.isspace()
    ]


def voice_clip(work, row, source):
    response = json.loads(source.read_text())
    verified_voice(response["voice_id"])
    times = timing(row, response["alignment"])
    mp3 = work / (row["file"] + ".mp3")
    mp3.write_bytes(base64.b64decode(response["audio_base64"], validate=True))
    voice = decode(mp3)
    start = round(RATE * row["start"])
    limit = round(RATE * row["end"]) - start
    # Keep word times in the original decoded time base. Never truncate spoken syllables.
    if len(voice) > limit and max(map(abs, voice[limit:])) < 0.001:
        voice = voice[:limit]
    if len(voice) > limit:
        # Only fit small overruns. Preserve pitch and use the exact same PCM for Rhubarb.
        speed = len(voice) / (limit - round(0.04 * RATE))
        if speed > 1.18:
            raise ValueError("Check pace before editing: " + row["file"])
        voice = array(
            "f",
            subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-f",
                    "f32le",
                    "-ar",
                    str(RATE),
                    "-ac",
                    "1",
                    "-i",
                    "-",
                    "-af",
                    f"atempo={speed}",
                    "-f",
                    "f32le",
                    "-",
                ],
                input=voice.tobytes(),
            ),
        )
        times = [x / speed for x in times]
        row["tempo"] = speed
    if len(voice) > limit or max(times) * RATE >= len(voice) or not voice:
        raise ValueError("Take outside slot: " + row["file"])
    rms = math.sqrt(sum(v * v for v in voice) / len(voice))
    if rms < 1e-5:
        raise ValueError("Silent recording")
    gain = min(0.81 / max(map(abs, voice)), 10 ** (-19.8 / 20) / rms)
    row.update(
        recorded=True,
        end=row["start"] + len(voice) / RATE,
        onsets=[frame(row["start"] + sec) for sec in times],
    )
    if not all(a < b for a, b in zip(row["onsets"], row["onsets"][1:])):
        raise ValueError("Non-increasing words")
    if row["role"] != "Narrator":
        path = work / (row["file"] + ".wav")
        save(path, voice)
        row["mouth"] = pause_gate(analyse(row, path, work), voice)
    return start, array("f", (gain * v for v in voice))


def effects():
    track = array("f", [0]) * TOTAL
    rng = random.Random(301)
    hits = []

    def hit(t, kind, hz, sec, level, noise):
        hits.append((t, kind))
        n = round(sec * RATE)
        for i in range(n):
            u = i / n
            v = (
                math.sin(math.tau * hz * i / RATE * (1 - 0.28 * u)) * (1 - noise)
                + rng.uniform(-1, 1) * noise
            )
            track[(round(t * RATE) + i) % TOTAL] += (
                level * min(1, i / 63) * math.exp(-5 * u) * v
            )

    for at in (0, 39.36):
        hit(at, "flare", 125, 0.64, 0.078, 0.77)
    for _ in range(165):
        hit(
            round(rng.uniform(-0.6, 3.54), 4),
            "sizzle",
            rng.uniform(1200, 4100),
            0.052,
            0.014,
            0.91,
        )
    for at in (4, 5.64, 7.19, 16.58, 17.58, 29.03, 37.18):
        hit(at, "swish", 246, 0.382, 0.047, 0.69)
    for at in (12.94, 14.24, 15.46, 19.09, 19.57, 20.68, 21.16, 25.79, 26.27):
        hit(at, "board", 128, 0.28, 0.16, 0.28)
        hit(at + 0.034, "bun", 403, 0.148, 0.061, 0.65)
    for at in (21.9, 22.38):
        for i in range(5):
            hit(at + i * 0.148, "scratch", 890, 0.139, 0.032, 0.87)
    for at in (27.07, 32.72):
        for hz in (1294, 1984, 3321):
            hit(at, "service bell", hz, 0.68, 0.052, 0)
    for at in (35.56, 35.87, 36.16, 36.47, 36.8):
        hit(at, "step", 118, 0.17, 0.061, 0.28)
    return track, sorted(hits)


def assemble(take, draft):
    os.umask(0o077)
    if not take.isalnum():
        raise ValueError("Invalid take")
    music = HOME / "In-This-Town-Bakgrundsmusik.wav"
    if hashlib.sha256(music.read_bytes()).hexdigest() != MUSIC:
        raise ValueError("Wrong music")
    work = HOME / take
    work.mkdir(exist_ok=False)
    plan = guide()
    speech = array("f", [0]) * TOTAL
    if not draft:
        for row in plan["slots"]:
            start, clip = voice_clip(
                work, row, HOME / "voices" / (row["file"] + ".json")
            )
            speech[start : start + len(clip)] = clip
    bed = decode(music)
    if len(bed) != 45 * RATE:
        raise ValueError("Unexpected music length")
    # Use a contiguous 40 s. Crossfade the preceding tail across the loop boundary.
    overlap = round(0.18 * RATE)
    for i in range(overlap):
        u = i / overlap
        bed[i] = bed[i + TOTAL] * math.cos(u * math.pi / 2) + bed[i] * math.sin(
            u * math.pi / 2
        )
    gain = min(
        0.37 / max(map(abs, bed)),
        10 ** (-25 / 20) / math.sqrt(sum(v * v for v in bed) / len(bed)),
    )
    sfx, hits = effects()
    duck = array("f", [1]) * TOTAL
    for r in plan["slots"]:
        lo = round(r["start"] * RATE)
        hi = round(r["end"] * RATE)
        for i in range(max(0, lo - 4800), min(TOTAL, hi + 9600)):
            duck[i] = min(
                duck[i], 0.56 + 0.44 * max(0, (lo - i) / 4800, (i - hi) / 9600)
            )
    mixed = array(
        "f", (speech[i] + sfx[i] + bed[i] * gain * duck[i] for i in range(TOTAL))
    )
    peak = max(map(abs, mixed))
    factor = min(1, 0.917 / peak)
    save(work / "dialogue.wav", (array("f", (v * factor for v in mixed))))
    plan.update(
        music=True,
        samples=len(mixed),
        effects=hits,
        peak=peak * factor,
        music_sha256=MUSIC,
    )
    (work / "audio.json").write_text(json.dumps(plan, indent=2))
    print(work, len(hits), len(mixed), plan["peak"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("take")
    parser.add_argument(
        "--guide", action="store_true", help="No speech. Never eligible for production."
    )
    args = parser.parse_args()
    assemble(args.take, args.guide)
