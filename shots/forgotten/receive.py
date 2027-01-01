"""Run on the connected controller as soon as the private transfer is verified."""

import os, sys, subprocess
from storyboard import ROOT

sys.path.insert(0, str(ROOT))
from shots.last100.episode.fetch import collect
from encoding import verify

if __name__ == "__main__":
    timing = ROOT / "local/forgotten/master/timing.json"
    dest = timing.with_name("The-Forgotten-Job.mp4")
    collect(
        sys.argv[1],
        "forgotten-01",
        os.environ.pop("TOWN_DOWNLOAD_TOKEN"),
        dest,
        timing=timing,
    )
    verify(dest, dict(width=540, height=960, fps=30), 1200)
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(dest),
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    print("Verified", dest)
