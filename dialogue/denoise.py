"""Brusreducera fristående sRGB-rutor. Blanda aldrig intilliggande bildrutor."""

from pathlib import Path
import tempfile
import subprocess as sp
import argparse
from time import perf_counter
import numpy as np
from PIL import Image

OIDN = (
    Path(__file__).resolve().parents[1]
    / "local/oidn-2.5.1.x86_64.linux/bin/oidnDenoise"
)


def require_oidn():
    if not OIDN.is_file():
        raise FileNotFoundError("Kör ./install_oidn.sh för profilen fast60.")


def filter_image(source, target):
    require_oidn()
    with tempfile.TemporaryDirectory() as work:
        color = Path(work) / "source.pfm"
        result = Path(work) / "result.pfm"
        with Image.open(source) as image:
            rgb = np.asarray(image.convert("RGB"), dtype="<f4") / 255
        h, w = rgb.shape[:2]
        with color.open("wb") as stream:
            # PFM anger negativ skala för little endian, nedersta raden först.
            stream.write(f"PF\n{w} {h}\n-1.0\n".encode())
            stream.write(rgb[::-1].tobytes())
        sp.run(
            [
                str(OIDN),
                "-d",
                "cpu",
                "--threads",
                "4",
                "-q",
                "fast",
                "--ldr",
                str(color),
                "--srgb",
                "-o",
                str(result),
            ],
            check=True,
            stdout=sp.DEVNULL,
        )
        with result.open("rb") as stream:
            if (
                stream.readline().strip() != b"PF"
                or stream.readline().split() != [str(w).encode(), str(h).encode()]
                or float(stream.readline()) != -1.0
            ):
                raise ValueError(f"Felaktig PFM-header för {source}")
            clean = np.fromfile(stream, dtype="<f4").reshape(h, w, 3)[::-1]
            if not np.isfinite(clean).all():
                raise ValueError(f"Ogiltiga färger i {source}")
        Image.fromarray(np.clip(clean * 255 + 0.5, 0, 255).astype("uint8")).save(
            target, compress_level=1
        )


def denoise(frames, first, last):
    if last < first or first < 1:
        raise ValueError((first, last))
    require_oidn()
    dest = frames.parent / "clean"
    dest.mkdir(exist_ok=True)
    start = perf_counter()
    for i in range(first, last + 1):
        name = f"{i:05}.png"
        filter_image(frames / name, dest / name)
    print(f"OIDN: {last-first+1} bilder på {perf_counter()-start:.3f} s", flush=True)
    return dest


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("frames", type=Path)
    args.add_argument("first", type=int)
    args.add_argument("last", type=int)
    denoise(**vars(args.parse_args()))
