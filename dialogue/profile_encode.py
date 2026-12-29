"""Measure existing PNGs without rendering again. Diagnostic outputs are not production jobs."""

import argparse
import json
from pathlib import Path
import re
import subprocess as sp
from time import perf_counter


def measure(frames, wav, out, count, nvenc=False):
    out.mkdir(parents=True, exist_ok=False)
    for i in range(1, count + 1):
        if not (frames / f"{i:05d}.png").is_file():
            raise FileNotFoundError(i)
    report = {
        "frames": count,
        "fps": 30,
        "size": [540, 960],
        "ffmpeg": sp.check_output(["ffmpeg", "-version"], text=True).splitlines()[0],
        "seconds": {},
        "quality": {},
    }

    def save():
        (out / "profile.json").write_text(json.dumps(report, indent=2) + "\n")

    def timed(key, cmd):
        t = perf_counter()
        data = sp.check_output(cmd)
        report["seconds"][key] = round(perf_counter() - t, 5)
        print(key, report["seconds"][key], flush=True)
        save()
        return data

    base = [
        "ffmpeg",
        "-nostdin",
        "-n",
        "-v",
        "error",
        "-framerate",
        "30",
        "-start_number",
        "1",
        "-i",
        str(frames / "%05d.png"),
    ]
    tone = "eq=saturation=1.09,setsar=1,format=yuv420p"
    original = "nlmeans=s=6:p=5:r=11," + tone
    for name, filters in [("decode_color", tone), ("decode_color_nlmeans", original)]:
        timed(
            name,
            base
            + ["-filter_complex", filters, "-frames:v", str(count), "-f", "null", "-"],
        )
    cpu = ["-c:v", "libx264", "-preset", "fast", "-crf", "15"]
    cases = [
        ("original", original, cpu),
        ("control_no_nlmeans", tone, cpu),
        (
            "control_veryfast",
            tone,
            ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14"],
        ),
    ]
    if nvenc:
        cases.append(
            (
                "control_nvenc",
                tone,
                [
                    "-c:v",
                    "h264_nvenc",
                    "-preset",
                    "p5",
                    "-tune",
                    "hq",
                    "-rc",
                    "vbr",
                    "-cq",
                    "15",
                    "-b:v",
                    "0",
                ],
            )
        )
    for name, filters, codec in cases:
        movie = out / (name + ".mp4")
        timed(
            name,
            base
            + [
                "-i",
                str(wav),
                "-filter_complex",
                "[0:v]" + filters + "[out]",
                "-map",
                "[out]",
                "-map",
                "1:a",
                "-t",
                str(count / 30),
                "-af",
                "apad",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                *codec,
                "-movflags",
                "+faststart",
                str(movie),
            ],
        )
        probe = json.loads(
            timed(
                "probe_" + name,
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)],
            )
        )
        v, a = probe["streams"]
        if (
            v["width"],
            v["height"],
            v["avg_frame_rate"],
            int(v["nb_frames"]),
            a["codec_type"],
        ) != (540, 960, "30/1", count, "audio"):
            raise ValueError(movie)
        report["quality"][name] = {"bytes": movie.stat().st_size}
        if name != "original":
            ref = "original" if name == "control_no_nlmeans" else "control_no_nlmeans"
            result = sp.run(
                [
                    "ffmpeg",
                    "-hide_banner",
                    "-i",
                    str(out / (ref + ".mp4")),
                    "-i",
                    str(movie),
                    "-filter_complex",
                    "[0:v][1:v]ssim",
                    "-an",
                    "-f",
                    "null",
                    "-",
                ],
                stderr=sp.PIPE,
                text=True,
                check=True,
            )
            report["quality"][name].update(
                reference=ref, ssim=float(re.search(r"All:([0-9.]+)", result.stderr)[1])
            )
        save()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("frames", type=Path)
    p.add_argument("wav", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--count", type=int, default=150, choices=range(1, 151), metavar="1..150"
    )
    p.add_argument("--nvenc", action="store_true")
    measure(**vars(p.parse_args()))
