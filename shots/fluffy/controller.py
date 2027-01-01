"""Offline preparation plus explicit transfer/receive steps. Never creates a Pod."""

import argparse, sys, subprocess as sp, os
from audio import prepare, ROOT, D, HOME, eli
from handoff import make_bundle
from transfer import transfer


def finalize():
    work = prepare(True)
    for source, script, args in [
        (eli.rig_source(), "build.py", ["--", str(work), "--episode"]),
        (work / "Silent.blend", "check.py", []),
        (work / "Episode.blend", "check.py", []),
    ]:
        sp.run(
            [
                "blender",
                "-b",
                "-Y",
                str(source),
                "--python-exit-code",
                "1",
                "-P",
                str(D / script),
                *args,
            ],
            check=True,
        )
    make_bundle(work, HOME / "Fluffy-GPU.zip", episode="fluffy")


def receive(pod):
    sys.path.insert(0, str(ROOT))
    from shots.last100.episode.fetch import collect
    from encoding import verify

    work = HOME / "master"
    dest = work / "Me-No-Fat-Me-Fluffy.mp4"
    collect(
        pod,
        "fluffy-01",
        os.environ.pop("TOWN_DOWNLOAD_TOKEN"),
        dest,
        timing=work / "timing.json",
    )
    verify(dest, dict(width=540, height=960, fps=30), 1500)
    sp.run(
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    cmd = parser.add_subparsers(dest="action", required=True)
    cmd.add_parser("finalize")
    upload = cmd.add_parser("transfer")
    upload.add_argument("ssh_alias")
    upload.add_argument("pod_id")
    cmd.add_parser("receive").add_argument("pod_id")
    args = parser.parse_args()
    if args.action == "finalize":
        finalize()
    elif args.action == "transfer":
        transfer(args.ssh_alias, args.pod_id, episode="fluffy")
    else:
        receive(args.pod_id)
