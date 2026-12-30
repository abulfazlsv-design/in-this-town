"""Frame numbers are 1-based. Word starts for the confirmed recordings."""

from bisect import bisect_right

MEME = "I'm from favela. You disrespect me. I shotta you."
NARRATION = "In this town, every word you say brings you closer to death. And while most people have millions of words left… this guy only has a hundred."
VOICE = "in this town"
FPS, FRAMES = 30, 450
MEME_FRAMES = [2, 8, 14, 41, 47, 69, 89, 95, 108]
NARRATION_FRAMES = [
    154,
    158,
    165,
    182,
    194,
    200,
    205,
    216,
    222,
    227,
    242,
    247,
    270,
    274,
    280,
    287,
    294,
    300,
    315,
    318,
    327,
    346,
    353,
    360,
    369,
    373,
    376,
]
GROUPS = (2, 1, 1, 2, 1, 2, 3, 2, 2, 2, 3, 2, 3, 1, 3, 2, 2, 2)
assert sum(GROUPS) == len((MEME + " " + NARRATION).split())


def starts(seconds, offset, count, limit):
    if len(seconds) != count:
        raise ValueError(f"Expected {count} word starts")
    frames = [offset + round(x * FPS) for x in seconds]
    if (
        frames[0] < offset
        or frames[-1] > limit
        or any(a >= b for a, b in zip(frames, frames[1:]))
    ):
        raise ValueError("Check word starts and clip duration")
    return frames


def schedule(meme=None, narration=None):
    m = MEME_FRAMES if meme is None else starts(meme, 1, 9, 131)
    n = NARRATION_FRAMES if narration is None else starts(narration, 151, 27, 450)
    if m[0] < 2:
        raise ValueError("Leave frame 1 for the opening counter")
    return dict(
        meme=m,
        narration=n,
        impact=m[-1] + 17,
        reveal=n[-1],
        words=(MEME + " " + NARRATION).split(),
    )


def captions(plan):
    times = plan["meme"] + plan["narration"]
    i = 0
    for length in GROUPS:
        end = i + length
        for j in range(i, end):
            stop = times[j + 1] if j + 1 < len(times) else 451
            if j == 8:
                stop = min(times[j] + 10, 151)
            if j == len(times) - 1:
                stop = min(times[j] + 18, 451)
            yield times[j], stop, plan["words"][i:end], j - i
        i = end


def counter(f, start, events):
    i = bisect_right(events, f)
    dt = f - events[i - 1] if i else 1000
    return start - i, (1.13, 1.08, 1.02, 0.985)[dt] if dt < 4 else 1.0


def talk(f, events):
    return any(0 <= f - k < 6 for k in events)
