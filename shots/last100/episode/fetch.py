"""Private, read-only client for the existing RunPod HTTPS download service."""

import argparse
import getpass
import hashlib
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib.parse import urlencode

LIMITS = {"manifest.json": 4096, "results.json": 16 << 20, "Dialogue.mp4": 512 << 20}


def collect(pod, job, token, dest, wait=1800, *, timing=None):
    if not re.fullmatch(r"[a-z0-9]{5,40}", pod) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_-]{0,62}", job
    ):
        raise ValueError("Ange Pod-id och jobbnamn")
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        raise ValueError("Kontrollera hämtningskoden")
    if dest.exists():
        raise FileExistsError(dest)
    deadline = time.monotonic() + wait
    expected = json.loads(
        (timing or Path(__file__).with_name("timing.json")).read_text()
    )
    if expected["pending_voices"]:
        raise ValueError("Ofärdig ljudmix")

    def download(name):
        while True:
            conn = HTTPSConnection(pod + "-8080.proxy.runpod.net", timeout=120)
            try:
                conn.request(
                    "POST",
                    "/download",
                    urlencode(dict(token=token, job=job, file=name)),
                    {"Content-Type": "application/x-www-form-urlencoded"},
                )
                res = conn.getresponse()
                if res.status == 200:
                    n = int(res.getheader("Content-Length", "0"))
                    if not 0 < n <= LIMITS[name]:
                        raise ValueError("Felaktig filstorlek")
                    data = res.read(n)
                    if len(data) != n:
                        raise ValueError("Ofullständig hämtning")
                    return data
                if (
                    name != "manifest.json"
                    or res.status not in (404, 503)
                    or time.monotonic() >= deadline
                ):
                    raise RuntimeError(f"Hämtning avbruten, HTTP {res.status}")
            finally:
                conn.close()
            time.sleep(10)

    manifest = json.loads(download("manifest.json"))

    def checked(name):
        data = download(name)
        if hashlib.sha256(data).hexdigest() != manifest[name]:
            raise ValueError("Kontrollsumman stämmer inte")
        return data

    report = json.loads(checked("results.json"))
    if (
        report.get("scene_sha256") != expected["scene_sha256"]
        or report.get("frames") != expected["frames"]
        or report.get("method") != "optix"
    ):
        raise ValueError("Fel jobb eller scen")
    with tempfile.NamedTemporaryFile(dir=dest.parent) as tmp:
        tmp.write(checked("Dialogue.mp4"))
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pod")
    parser.add_argument("job")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    collect(args.pod, args.job, getpass.getpass("Hämtningskod (dold) "), args.output)
    print("Verifierad", args.output)
