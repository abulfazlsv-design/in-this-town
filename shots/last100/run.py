"""Use the existing RunPod image with this verified source bundle, no installation."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from docker import pod

if __name__ == "__main__":
    # Only the working tree changes. The same mounted vault, download server,
    # privilege drop, token stripping and optional stop remain in effect.
    pod.ROOT = ROOT
    sys.argv[1:] = ["job", *sys.argv[1:], "--scene", "last100"]
    pod.main()
