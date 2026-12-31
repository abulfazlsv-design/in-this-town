"""One-based frames. The script and all transfers use a single ledger."""

FPS = 30
END = 3600


def frame(sec):
    return 1 + round(sec * FPS)


LINES = [
    (
        "01_life",
        15.25,
        28.77,
        "Narrator",
        "Meet Eli. He's spent his entire life trying to say as little as possible. He orders food by pointing, answers questions by nodding, and once survived an entire school presentation using nothing but pictures.",
    ),
    (
        "02_call",
        30.5,
        36.02,
        "Narrator",
        "But one afternoon, Eli received a message that made him forget all about saving his words.",
    ),
    (
        "03_discovery",
        45.1,
        51.42,
        "Narrator",
        "His mother had just one word left. And according to the doctor, there was only one way to save her.",
    ),
    ("04_doctor", 51.55, 54.11, "Doctor", "Someone has to give her their words."),
    (
        "05_catch",
        54.45,
        59.65,
        "Narrator",
        "But there was a catch. Once you gave your words away, you could never take them back.",
    ),
    (
        "06_file",
        60.3,
        66.06,
        "Narrator",
        "Before Eli could make a decision, the doctor recognized his name and opened an old medical record.",
    ),
    (
        "07_birth",
        68,
        73.92,
        "Narrator",
        "Eli had been born with zero words. His mother had given him almost everything she had.",
    ),
    (
        "08_memories",
        75.4,
        81.48,
        "Narrator",
        "For years, Eli thought his mother was just quiet. Now he finally understood why.",
    ),
    (
        "09_gift",
        90.8,
        95.12,
        "Narrator",
        "He gave her ninety-nine words. And kept just one for himself.",
    ),
    ("10_mother", 100, 101.52, "Mother", "Why would you do that?"),
    ("11_friend", 106.06, 108.22, "Jay", "Bro, why didn't you just ask me?"),
    ("12_eli", 112.45, 113.89, "Eli", "ARE YOU SERIOUS?"),
    (
        "13_end",
        114.8,
        119.44,
        "Narrator",
        "And that was the day Eli realized he really needed to make more friends.",
    ),
]
CUTS = [
    (1, "Nine"),
    (39, "Accusation"),
    (78, "Kai"),
    (87, "Last words"),
    (110, "Fall"),
    (151, "Town"),
    (241, "Prince"),
    (266, "Bea"),
    (283, "Millions"),
    (313, "Jay"),
    (331, "Find Eli"),
    (376, "Hundred"),
]
CUTS += [
    (frame(t), title)
    for t, title in [
        (15, "Lunch"),
        (18.9, "Point"),
        (22.35, "Nod"),
        (23.99, "Cashier"),
        (24.8, "Presentation"),
        (27.5, "Laughter"),
        (29, "Smile"),
        (30, "Buzz"),
        (32.4, "Message"),
        (35.9, "Sprint"),
        (39.1, "Panic"),
        (41.55, "Entrance"),
        (44, "One"),
        (47.7, "Diagnosis"),
        (51.4, "Doctor"),
        (54.2, "Machine"),
        (57, "Cost"),
        (60, "Recognition"),
        (62.65, "Record"),
        (68, "Newborn"),
        (71, "First transfer"),
        (75, "Notes"),
        (78.1, "Goal"),
        (81.25, "Child hug"),
        (84.2, "Approach"),
        (87, "Selection"),
        (88.6, "Refusal"),
        (90, "Confirm"),
        (90.9, "Exchange"),
        (95.6, "Tears"),
        (97, "Embrace"),
        (99.15, "Why"),
        (102, "Resolve"),
        (105, "Arrival"),
        (106.03, "Friend"),
        (108.4, "Million"),
        (110.3, "Receipt"),
        (112.35, "Seriously"),
        (114.1, "Friends"),
        (118.4, "Loop"),
    ]
]
BASE = {
    "Eli": 100,
    "Crowd": 9,
    "Kai": 64239,
    "Prince": 8472193,
    "Bea": 309811,
    "Jay": 8355699,
    "Rue": 40133,
    "Doctor": 67293,
    "Mother": 1,
    "Cash": 328011,
    "Finn": 71945,
    "Kit": 13278,
}
TRANSFERS = [
    (frame(72.75), "Mother", "Eli", 5000000),
    (frame(90.7), "Eli", "Mother", 99),
    (frame(110.5), "Jay", "Eli", 1000000),
]


def balance(name, f, events):
    birth = frame(68) <= f < frame(75)
    if name in ("Eli", "Mother"):
        if birth:
            return ((0, 5000000) if name == "Eli" else (5000001, 1))[
                int(f >= TRANSFERS[0][0])
            ]
        if frame(75) <= f < frame(84.2) and name == "Eli":
            return 4127042
    n = BASE[name]
    for at, giver, recipient, amount in TRANSFERS[1:]:
        if f >= at:
            n += amount * ((recipient == name) - (giver == name))
    return n - sum(t <= f for t in events.get(name, ()))


def slots():
    return [
        dict(file=k + ".wav", start=a, end=b, role=r, text=t) for k, a, b, r, t in LINES
    ]


def provisional(row):
    # Approximate reading rhythm only. Definitive timings come from recordings.
    words = row["text"].split()
    weights = [3 + len(w) ** 0.85 + 1.6 * (w[-1] in ".,?") for w in words]
    total = sum(weights)
    return [
        frame(row["start"] + (row["end"] - row["start"]) * sum(weights[:i]) / total)
        for i in range(len(words))
    ]
