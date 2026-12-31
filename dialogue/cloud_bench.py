"""Static Eli V4 benchmark or a verified V4 scene. Never loads an archived film."""

import argparse
import os
import shutil
import json
from pathlib import Path
from time import perf_counter
import wave
import eli
from verify_eli import measure_difference
from render_job import RENDERERS
from produce import finish, PRESETS, add_encoding_args


def measure(out, method, frames=150, encoder="x264", workers=0, shot=None):
    full = shot == "last100-full"
    episode = full or shot == "last100"
    limit = 3600 if full else 450 if episode else 150
    if method not in RENDERERS or not 1 <= frames <= limit:
        raise ValueError((method, frames))
    scene = eli.rig_source()
    preset = PRESETS["preview" if episode else "eli"]
    if shot is not None:
        if (
            shot not in ("hello", "last100", "last100-full")
            or method != "optix"
            or frames != limit
        ):
            raise ValueError(f"{shot} requires OptiX and {limit} frames")
        scene = (
            eli.ROOT
            / "shots"
            / ("last100/episode" if full else shot)
            / ("Silent.blend" if episode else "Hello.blend")
        )
        eli.check_scene_file(scene)
    out.mkdir(parents=True, mode=0o700)
    if episode:
        mix = Path(
            os.environ.get(
                "TOWN_EPISODE_AUDIO",
                eli.ROOT
                / (
                    "local/feature/master/dialogue.wav"
                    if full
                    else "local/words/master/dialogue.wav"
                ),
            )
        )
        record = json.loads(scene.with_name("timing.json").read_text())
        if full:
            if record["frames"] != frames or record["rig_sha256"] != eli.RIG_SHA:
                raise ValueError("Fel version av avsnittet")
            if record["pending_voices"] and os.getenv("TOWN_ALLOW_DRAFT") != "1":
                raise ValueError(
                    "Inspelningar saknas. Kräver uttryckligt val av arbetsmix."
                )
            if encoder == "x264":
                preset = dict(preset, crf=8, smooth=True)
        if not mix.is_file():
            raise ValueError("Saknar privat mix för The Last 100 Words")
        shutil.copyfile(mix, out / "dialogue.wav")
        if eli.sha(out / "dialogue.wav") != record["mix_sha256"]:
            raise ValueError("Fel ljudmix. Avbryter före rendering.")
    else:
        with wave.open(str(out / "dialogue.wav"), "wb") as track:
            track.setparams((1, 2, 48000, 0, "NONE", ""))
            track.writeframes(bytes(3200 * frames))
    (out / "timing.json").write_text(
        json.dumps(dict(duration=frames / 30, visual_standard=eli.STYLE))
    )
    start = perf_counter()
    report = finish(scene, out, method, frames, preset, encoder, workers)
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
        size=[preset["width"], preset["height"]],
        pipeline=eli.STYLE,
        static=shot is None,
        total_s=total,
        seconds_per_frame=total / frames,
        below_target=frames == limit and total < frames * 0.15,
    )
    text = json.dumps(report, indent=2)
    (out / "results.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("method", choices=RENDERERS)
    parser.add_argument("--frames", type=int, default=150)
    parser.add_argument("--scene", choices=["hello", "last100", "last100-full"])
    add_encoding_args(parser)
    args = parser.parse_args()
    measure(
        args.out.resolve(),
        args.method,
        args.frames,
        args.encoder or "x264",
        args.workers or 0,
        args.scene,
    )
