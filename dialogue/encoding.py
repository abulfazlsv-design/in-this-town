"""Bounded, ordered CPU denoising with optional overlap with Blender."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess as sp
from time import perf_counter, sleep

FILTER = "nlmeans=s=6:p=5:r=11"
ENCODERS = ("x264", "veryfast", "nvenc")


def codec(name, crf):
    if name == "nvenc":
        return [
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p5",
            "-tune",
            "hq",
            "-rc",
            "vbr",
            "-cq",
            str(crf),
            "-b:v",
            "0",
        ]
    if name not in ENCODERS:
        raise ValueError(name)
    return [
        "-c:v",
        "libx264",
        "-preset",
        "veryfast" if name == "veryfast" else "fast",
        "-crf",
        str(crf - 1 if name == "veryfast" else crf),
    ]


def check_nvenc():
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=size=540x960:rate=30",
            "-frames:v",
            "1",
            *codec("nvenc", 15),
            "-f",
            "null",
            "-",
        ],
        check=True,
    )


def filtered(frames, first, n, size):
    # Finish a bounded chunk in one process. No temporal filters or frame interpolation.
    started = perf_counter()
    data = sp.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-threads",
            "1",
            "-filter_threads",
            "1",
            "-f",
            "image2pipe",
            "-c:v",
            "png",
            "-i",
            "pipe:0",
            "-frames:v",
            str(n),
            "-vf",
            FILTER + ",format=yuv420p",
            "-threads",
            "1",
            "-pix_fmt",
            "yuv420p",
            "-f",
            "rawvideo",
            "-",
        ],
        input=b"".join(
            (frames / f"{i:05}.png").read_bytes() for i in range(first, first + n)
        ),
    )
    if len(data) != n * size:
        raise RuntimeError(f"Fel bildstorlek eller ofullständigt block vid {first}")
    return data, perf_counter() - started


def pipe_filtered(cmd, frames, count, preset, workers, producer=None):
    """Wait for a subsequent file (or Blender exit) before reading a PNG."""
    if not 1 <= workers <= 8:
        raise ValueError("Använd 1–8 filterprocesser")
    size = preset["width"] * preset["height"] * 3 // 2
    chunk = max(1, min(6, 5_000_000 // size))
    pending = deque()
    waiting = filter_work = write_time = 0.0
    started = perf_counter()
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:

        def drain():
            nonlocal filter_work, write_time
            raw, dt = pending.popleft().result()
            filter_work += dt
            before = perf_counter()
            encoder.stdin.write(raw)
            write_time += perf_counter() - before

        try:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for first in range(1, count + 1, chunk):
                    n = min(chunk, count - first + 1)
                    if producer is not None:
                        t = perf_counter()
                        while (
                            not producer.done()
                            and not (frames / f"{first+n:05}.png").exists()
                        ):
                            if pending and pending[0].done():
                                drain()
                            else:
                                sleep(0.015)
                        if producer.done() or first + n > count:
                            producer.result()
                        waiting += perf_counter() - t
                    pending.append(pool.submit(filtered, frames, first, n, size))
                    if len(pending) >= workers:
                        drain()
                while pending:
                    drain()
            encoder.stdin.close()
            if encoder.wait():
                raise sp.CalledProcessError(encoder.returncode, cmd)
        except BaseException:
            encoder.kill()
            raise
    return dict(
        filter_workers=workers,
        filter_worker_sum_s=filter_work,
        producer_window_s=waiting,
        pipe_write_s=write_time,
        ffmpeg_wall_s=perf_counter() - started,
    )


def verify(path, preset, count):
    streams = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,codec_type,width,height,nb_frames,avg_frame_rate,duration",
                "-of",
                "json",
                str(path),
            ]
        )
    )["streams"]
    video, audio = streams
    fps = preset["fps"]
    if (
        (
            video["codec_name"],
            video["width"],
            video["height"],
            int(video["nb_frames"]),
            video["avg_frame_rate"],
        )
        != ("h264", preset["width"], preset["height"], count, f"{fps}/1")
        or audio["codec_name"] != "aac"
        or abs(float(video["duration"]) - float(audio["duration"])) > 1 / fps
        or abs(float(video["duration"]) - count / fps) > 1 / fps
    ):
        raise RuntimeError("Kontrollera exportens längd, upplösning och spår.")
