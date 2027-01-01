"""One shot list drives camera cuts, dialogue windows and production cues."""

from pathlib import Path
import sys

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
BASE = D.parent / "last100"
sys.path[:0] = [str(BASE / "episode"), str(BASE), str(ROOT / "dialogue")]
from script import frame, provisional

FPS, END = 30, 1200
LINES = [
    ("01_alarm", 0.06, 1.87, "Boss", "ELI! WHAT ARE YOU DOING?!"),
    ("02_wait", 2, 3.97, "Eli", "Wait… I work here?"),
    (
        "03_monday",
        4,
        9.99,
        "Narrator",
        "In this town, every Monday, everyone loses one random memory. And today, Eli forgot how to do his job.",
    ),
    (
        "04_years",
        10,
        16.91,
        "Narrator",
        "He'd worked here for three years, but now he couldn't even remember how to make a burger.",
    ),
    (
        "05_copy",
        17,
        22.65,
        "Narrator",
        "Then he noticed his coworker. So he copied every single move he made.",
    ),
    ("06_success", 27, 28.94, "Narrator", "Somehow, it actually worked."),
    (
        "07_promotion",
        29.12,
        33.65,
        "Boss",
        "Congratulations, Eli! You're our new manager!",
    ),
    ("08_train", 34, 37.08, "Boss", "Your first assignment? Train the new guy."),
    ("09_cooked", 38, 39.29, "Eli", "I'm cooked."),
]
# Seconds, shot, aim, initial camera offset, final offset, target travel.
CUTS = [
    (
        0,
        "Flare",
        (-0.48, -1.05, 3.98),
        (0.6, -7.2, 1.48),
        (0.34, -3.74, 0.34),
        (0.45, 0.36, 0.53),
    ),
    (
        0.83,
        "Alarm",
        (-4.83, 0, 4.23),
        (2.3, -5.45, 0.23),
        (1.6, -4.76, 0.05),
        (0, 0, 0.15),
    ),
    (
        1.96,
        "Wait",
        (-0.2, -0.25, 4.36),
        (-2.2, -5.62, 0.49),
        (-1.1, -4.7, 0.3),
        (0.22, 0, -0.17),
    ),
    (4, "Town", (-4.8, 3, 5.25), (6, -26, 16), (1, -10, 2), (0, 0, 0)),
    (
        5.64,
        "Monday",
        (2.25, 4.69, 5.22),
        (0.48, -4.4, 0.15),
        (-0.07, -3.4, 0),
        (0, 0, 0.02),
    ),
    (
        7.12,
        "Blank",
        (0.1, 0, 4.45),
        (0.7, -4.35, 0.4),
        (-0.47, -3.92, 0.1),
        (0, 0, -0.27),
    ),
    (
        8.73,
        "Kitchen",
        (-0.12, -0.54, 3.36),
        (-2.7, -9.6, 2.4),
        (0.05, -8.44, 1.92),
        (0, 0, 0.23),
    ),
    (
        10,
        "Service",
        (-2.31, 4.68, 5.24),
        (-0.81, -4.79, 0.24),
        (0.22, -4.08, 0),
        (0, 0, 0),
    ),
    (
        11.85,
        "Wrong order",
        (-0.22, -1.11, 3.32),
        (-1.6, -6.84, 2.3),
        (0.94, -6.45, 1.86),
        (-0.23, 0, 0.01),
    ),
    (
        14.07,
        "Upside down",
        (-0.47, -1.78, 2.97),
        (1.3, -4.53, 2.56),
        (0.18, -3.9, 1.82),
        (-0.11, 0, 0.17),
    ),
    (
        15.96,
        "Double take",
        (0, -0.45, 4.44),
        (-0.3, -4.33, 0.32),
        (1.23, -3.6, 0.02),
        (0.31, 0, 0),
    ),
    (
        17.65,
        "Coworker",
        (4.93, -0.62, 3.72),
        (1.1, -7.67, 1.48),
        (-0.88, -6.71, 1.32),
        (-0.41, 0, -0.19),
    ),
    (
        19.57,
        "Copy",
        (2.35, -0.3, 3.24),
        (-1.7, -14.5, 2.45),
        (0.2, -13.62, 2.2),
        (0, 0, 0.14),
    ),
    (
        21.5,
        "Itch",
        (4.96, -0.03, 4.52),
        (-1.37, -5.49, 0.26),
        (0.27, -5.24, 0.16),
        (0.38, 0, 0),
    ),
    (
        22.34,
        "Echo",
        (0.28, -0.15, 4.43),
        (0.86, -5.55, 0.5),
        (0.22, -5.03, 0.15),
        (0.28, 0, 0.13),
    ),
    (
        23.55,
        "In sync",
        (2.43, -0.35, 3.32),
        (1.45, -14.25, 2.4),
        (-1.3, -13.96, 2.8),
        (0, 0, 0),
    ),
    (
        25.81,
        "Finish",
        (-0.49, -1.92, 3.04),
        (-1.77, -4.13, 1.6),
        (0.6, -3.59, 0.88),
        (0, 0, -0.03),
    ),
    (
        27.29,
        "Success",
        (-0.42, -0.8, 3.88),
        (0.85, -6.39, 0.18),
        (-0.31, -5.41, 0.4),
        (0.18, 0, 0.18),
    ),
    (
        29.03,
        "Promotion",
        (-4.79, -0.08, 4.27),
        (1.47, -6.04, 0.26),
        (2.42, -5.19, 0.52),
        (0.2, 0, 0),
    ),
    (
        30.92,
        "Award",
        (-2.36, -0.43, 3.75),
        (0.74, -14.06, 1.64),
        (-0.39, -13.13, 1.55),
        (0, 0, 0),
    ),
    (
        32.65,
        "Badge",
        (0.31, -0.5, 3.31),
        (1.05, -4.74, 0.47),
        (0.14, -2.58, 0.14),
        (-0.04, 0, 0.1),
    ),
    (
        34,
        "Assignment",
        (-4.72, -0.06, 4.28),
        (1.5, -5.12, 0.1),
        (2.32, -5.5, 0.48),
        (0.4, 0, 0),
    ),
    (
        35.56,
        "Trainee",
        (6.3, 0, 3.63),
        (-0.26, -8.54, 1.01),
        (0.09, -7.3, 0.57),
        (-1.41, 0, 0.06),
    ),
    (
        37.17,
        "Cooked",
        (0, -0.32, 4.52),
        (0.37, -5.16, 0.52),
        (0, -3.08, 0.22),
        (0, 0, 0),
    ),
    (
        39.33,
        "Loop",
        (-0.48, -1.05, 3.98),
        (0.3, -5.58, 0.81),
        (0.6, -7.2, 1.48),
        (0, 0, 0),
    ),
]


def guide():
    rows = []
    for stem, start, end, role, text in LINES:
        row = dict(
            file=stem,
            role=role,
            speaker=role,
            text=text,
            start=start,
            end=end,
            recorded=False,
        )
        row["onsets"] = provisional(row)
        rows.append(row)
    return dict(slots=rows, music=False)
