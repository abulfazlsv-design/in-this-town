"""Rhubarb adapter for the original mouth group. No replacement face geometry."""

if __package__:
    from .timeline import mouth_at
else:
    from timeline import mouth_at

# Rest is the exact supplied smile. Only speech cues change its width and height.
SCALE = {
    "A": (0.92, 0.24),
    "B": (1.05, 0.48),
    "C": (1.04, 0.89),
    "D": (0.97, 1.12),
    "E": (0.76, 0.91),
    "F": (0.54, 0.65),
    "G": (0.9, 0.38),
    "H": (1.02, 0.71),
}


def mouth_scale(lines, actor, t):
    for line in lines:
        if line["speaker"] == actor and line["start"] <= t < line["end"]:
            mix = mouth_at(line, t)
            if mix:
                x, z = (
                    sum(SCALE[cue][axis] * weight for cue, weight in mix.items())
                    for axis in (0, 1)
                )
                return (x, 1.0, z)
    return (1.0, 1.0, 1.0)
