"""On the designated existing 4090 only. Does not allocate a GPU or stop it."""

from pathlib import Path
import os, sys, subprocess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from docker import pod

if __name__ == "__main__":
    cards = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], text=True
    ).splitlines()
    if (
        len(cards) != 1
        or "RTX 4090" not in cards[0]
        or os.getenv("TOWN_STORAGE") != "encrypted"
    ):
        raise SystemExit("Requires one RTX 4090 and encrypted storage")
    pod.ROOT = ROOT
    # The external controller owns shutdown after validated download.
    os.environ.pop("TOWN_AUTO_STOP", None)
    os.environ.pop("TOWN_ALLOW_DRAFT", None)
    sys.argv[1:] = [
        "job",
        "fluffy-01",
        "--scene",
        "fluffy",
        "--renderer",
        "optix",
        "--encoder",
        "x264",
    ]
    pod.main()
