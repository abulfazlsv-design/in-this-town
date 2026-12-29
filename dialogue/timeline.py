"""Alla klockor i sekunder från första PCM-samplen."""

from math import ceil, sqrt
from array import array
import wave


def envelope(file, fps):
    with wave.open(str(file)) as audio:
        hz = audio.getframerate()
        pcm = array("h", audio.readframes(audio.getnframes()))
    result = []
    for i in range(ceil(len(pcm) * fps / hz)):
        region = pcm[round(i * hz / fps) : round((i + 1) * hz / fps)]
        rms = sqrt(sum(v * v for v in region) / max(1, len(region)))
        result.append(min(1, rms / 3800))
    return result


def line_at(lines, t):
    # Klipp på nästa talares inandning under pausen, max 100 ms före repliken.
    for i, line in enumerate(lines[1:], 1):
        previous = lines[i - 1]
        if t < max(line["start"] - 0.10, (previous["end"] + line["start"]) / 2):
            return previous
    return lines[-1]


def mouth_at(line, t):
    u = t - line["start"]
    if u < 0 or t >= line["end"]:
        return {}
    cues = line["mouth"]
    for i, cue in enumerate(cues):
        if not cue["start"] <= u < cue["end"]:
            continue
        symbol = cue["value"]
        if symbol == "X":
            return {}
        weights = {symbol: 1.0}
        # 20 ms samartikulation mot närliggande ljud. Ingen rörelse i vila.
        for j, dt in [(i - 1, u - cue["start"]), (i + 1, cue["end"] - u)]:
            if dt >= 0.02 or not 0 <= j < len(cues):
                continue
            v = cues[j]["value"]
            if v != symbol:
                w = 0.5 * (1 - dt / 0.02)
                weights[symbol] -= w
                if v != "X":
                    weights[v] = w
        return weights
    return {}
