"""Lokal förberedelse av en WAV och tidsatta Rhubarb-former per roll."""

from pathlib import Path
import json
import subprocess as sp
import wave

ROOT = Path(__file__).resolve().parents[1]
RHUBARB = ROOT / "local/tools/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb"
RATE = 48000
VOICES = {"Eli": "slt", "Crowd": "rms"}


def line_audio(line, base, folder, language):
    text = folder / "line.txt"
    text.write_text(line["text"], encoding="utf8")
    wav = folder / "line.wav"
    if "audio" in line:
        source = (base / line["audio"]).resolve(strict=True)
        if not source.is_relative_to(base) or source.suffix.lower() not in (
            ".wav",
            ".mp3",
            ".ogg",
            ".flac",
            ".m4a",
        ):
            raise ValueError("Välj en lokal ljudfil i manusmappen.")
        audio = ["-protocol_whitelist", "file", "-i", str(source)]
        effects = "aresample=48000"
    else:
        if not line.get("flite_test") or language != "en":
            raise ValueError(
                "Ange en godkänd lokal ljudfil i audio. Flite är endast för uttryckliga tester."
            )
        voice = VOICES[line["speaker"]]
        # Texten läses som en fil så citattecken inte tolkas som filter.
        audio = ["-f", "lavfi", "-i", f"flite=textfile=line.txt:voice={voice}"]
        effects = "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.045,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.055,areverse,volume=1.6"
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            *audio,
            "-af",
            effects,
            "-ac",
            "1",
            "-ar",
            str(RATE),
            "-c:a",
            "pcm_s16le",
            "line.wav",
        ],
        cwd=folder,
        check=True,
    )
    mode = (
        ["-r", "pocketSphinx", "-d", "line.txt"]
        if language == "en"
        else ["-r", "phonetic"]
    )
    sp.run(
        [
            str(RHUBARB),
            "-q",
            "--threads",
            "2",
            "--extendedShapes",
            "GHX",
            "-f",
            "json",
            *mode,
            "-o",
            "sync.json",
            "line.wav",
        ],
        cwd=folder,
        check=True,
    )
    with wave.open(str(wav)) as stream:
        samples = stream.readframes(stream.getnframes())
    cues = json.loads((folder / "sync.json").read_text())["mouthCues"]
    if not any(c["value"] != "X" for c in cues):
        raise ValueError("Rhubarb hittade inget tal i " + str(wav))
    return samples, cues


def prepare(script, out):
    if not RHUBARB.exists():
        raise FileNotFoundError("Kör ./install_rhubarb.sh först.")
    script = script.resolve()
    data = json.loads(script.read_text())
    lines = data["lines"]
    if not lines:
        raise ValueError("Tomt manus")
    out.mkdir(parents=True, exist_ok=False)
    track = bytearray(round(0.1 * RATE) * 2)
    for i, line in enumerate(lines):
        if (
            line["speaker"] not in VOICES
            or not line["text"].strip()
            or not 0 <= line.get("pause", 0.2) <= 60
        ):
            raise ValueError(line)
        directory = out / f"line-{i + 1}"
        directory.mkdir()
        pcm, cues = line_audio(line, script.parent, directory, data["language"])
        line["start"] = len(track) / (2 * RATE)
        track.extend(pcm)
        line["end"] = len(track) / (2 * RATE)
        line["mouth"] = cues
        track.extend(bytes(round(RATE * line.get("pause", 0.2)) * 2))
    with wave.open(str(out / "dialogue.wav"), "wb") as audio:
        audio.setparams((1, 2, RATE, 0, "NONE", "NONE"))
        audio.writeframes(track)
    data["duration"] = len(track) / (2 * RATE)
    (out / "timing.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    return data


if __name__ == "__main__":
    import sys

    prepare(*map(Path, sys.argv[1:]))
