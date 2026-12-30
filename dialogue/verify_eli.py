"""Audit the one CPU render without rendering or decoding any other scene."""

import json
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageStat
from eli import REFERENCE, ROOT, IMAGE_SHA, source, rig_source, sha
from encoding import FILTER


def measure_difference(raw):
    with TemporaryDirectory() as work:
        result = Path(work) / "still.png"
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(raw),
                "-vf",
                FILTER,
                "-frames:v",
                "1",
                str(result),
            ],
            check=True,
        )
        a, b = [Image.open(path).convert("RGB") for path in (REFERENCE, result)]
        diff = ImageChops.difference(a, b)
        if a.size != (512, 910) or b.size != a.size or sha(REFERENCE) != IMAGE_SHA:
            raise ValueError("Avvikelse från Eli V4")
        r, g, blue = diff.split()
        identical = ImageChops.lighter(r, ImageChops.lighter(g, blue)).histogram()[0]
        return {
            "mae_rgb": sum(ImageStat.Stat(diff).mean) / 3,
            "source_sha256": sha(source()),
            "rig_sha256": sha(rig_source()),
            "raw_sha256": sha(raw),
            "reference_sha256": sha(REFERENCE),
            "filtered_sha256": sha(result),
            "byte_identical": result.read_bytes() == REFERENCE.read_bytes(),
            "identical_pixels": identical,
            "filter": FILTER,
            "width": a.width,
            "height": a.height,
            "frame": 1,
        }


def compare(raw):
    result = measure_difference(raw)
    if result["mae_rgb"] != 0:
        raise ValueError("Avvikelse från Eli V4")
    return dict(result, renderer="Cycles CPU", samples=36)


if __name__ == "__main__":
    print(json.dumps(compare(ROOT / "benchmarks/eli-v4/raw.png"), indent=2))
