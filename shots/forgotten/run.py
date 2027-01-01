"""Entrypoint in the private bundle on a dedicated, pre-authorized V4 Pod."""

import os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from docker import pod

if __name__ == "__main__":
    pod.ROOT = ROOT
    os.environ.pop("TOWN_ALLOW_DRAFT", None)
    sys.argv[1:] = [
        "job",
        "forgotten-01",
        "--scene",
        "forgotten",
        "--stop",
        "--grace",
        "90",
    ]
    pod.main()
