"""Static Eli V4 benchmark or a verified, silent V4 scene. Never loads an archived film."""

import argparse
import json
from pathlib import Path
from time import perf_counter
import wave
import eli
from verify_eli import measure_difference
from render_job import RENDERERS
from produce import finish, PRESETS, add_encoding_args


def measure(out, method, frames=150, encoder="x264", workers=0, shot=None):
    if method not in RENDERERS or not 1 <= frames <= 150:
        raise ValueError((method, frames))
    scene = eli.rig_source()
    if shot is not None:
        if (shot, method, frames) != ("hello", "optix", 150):
            raise ValueError("hello requires OptiX and 150 frames")
        scene = eli.ROOT / "shots/hello/Hello.blend"
        eli.check_scene_file(scene)
    out.mkdir(parents=True)
    with wave.open(str(out / "dialogue.wav"), "wb") as track:
        track.setparams((1, 2, 48000, 0, "NONE", ""))
        track.writeframes(bytes(3200 * frames))
    (out / "timing.json").write_text(
        json.dumps(dict(duration=frames / 30, visual_standard=eli.STYLE))
    )
    start = perf_counter()
    report = finish(scene, out, method, frames, PRESETS["eli"], encoder, workers)
    total = perf_counter() - start
    # Audit the filtered still before H.264, outside the timed render/encode path.
    if shot is None:
        report["reference_check"] = measure_difference(out / "frames/00001.png")
        report["reference_check_s"] = perf_counter() - start - total
    else:
        # A moving camera and animated pose cannot match the still.
        report.update(shot=shot, scene_sha256=eli.sha(scene))
    report.update(
        method=method,
        fps=30,
        size=[512, 910],
        pipeline=eli.STYLE,
        static=shot is None,
        total_s=total,
        seconds_per_frame=total / frames,
        below_target=frames == 150 and total < 22.5,
    )
    text = json.dumps(report, indent=2)
    (out / "results.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("method", choices=RENDERERS)
    parser.add_argument("--frames", type=int, default=150)
    parser.add_argument("--scene", choices=["hello"])
    add_encoding_args(parser)
    args = parser.parse_args()
    if not 1 <= args.frames <= 150:
        parser.error("1–150 rutor")
    measure(
        args.out.resolve(),
        args.method,
        args.frames,
        args.encoder or "x264",
        args.workers or 0,
        args.scene,
    )
