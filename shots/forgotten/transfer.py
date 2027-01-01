"""Private transfer from the connected host. No allocation, no billing or render calls."""

from pathlib import Path
import hashlib, json, re, shlex, subprocess, sys
from zipfile import ZipFile

HOME = Path(__file__).resolve().parents[2] / "local/forgotten"
# Run on an authenticated dedicated Pod. Keep the unencrypted working copy off FUSE.
UNPACK = """
import hashlib, os, sys, tempfile, zipfile
from pathlib import Path
if os.getenv('RUNPOD_POD_ID') != sys.argv[1] or os.getenv('TOWN_STORAGE') != 'encrypted':
    raise SystemExit('Wrong Pod or storage')
if os.geteuid() not in (0,10001): raise SystemExit('Wrong UID')
os.umask(0o077)
with tempfile.TemporaryFile(dir='/tmp') as tmp:
    while block:=sys.stdin.buffer.read(1048576):
        tmp.write(block)
    tmp.seek(0)
    if hashlib.file_digest(tmp,'sha256').hexdigest()!=sys.argv[2]:
        raise SystemExit('Transfer mismatch')
    tmp.seek(0)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None: raise SystemExit('Invalid payload')
        if os.geteuid()==0:
            os.setgroups([])
            os.setgid(10001)
            os.setuid(10001)
        dest=tempfile.mkdtemp(prefix='sunny-',dir='/tmp')
        z.extractall(dest)
        print(dest)
"""


def transfer(host, pod, *, episode="forgotten"):
    if episode not in ("forgotten", "fluffy"):
        raise ValueError(episode)
    home = HOME.parent / episode
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,100}", host) or not re.fullmatch(
        r"[a-z0-9]{5,40}", pod
    ):
        raise ValueError("Expected configured SSH alias and Pod id")
    archive = home / f"{episode.title()}-GPU.zip"
    timing = home / "master/timing.json"
    meta = json.loads(timing.read_text())
    if (
        meta["pending_voices"]
        or not meta["music"]
        or meta["frames"] != (1500 if episode == "fluffy" else 1200)
        or meta["shot"] != episode
    ):
        raise ValueError("Final mix required")
    with ZipFile(archive) as z:
        if z.read(f"local/{episode}/master/timing.json") != timing.read_bytes():
            raise ValueError("Wrong archive")
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        cmd = shlex.join(["python3", "-I", "-c", UNPACK, pod, digest])
        subprocess.run(
            [
                "ssh",
                "-T",
                "-oBatchMode=yes",
                "-oStrictHostKeyChecking=yes",
                "-oForwardAgent=no",
                "-oConnectTimeout=10",
                host,
                cmd,
            ],
            stdin=stream,
            timeout=90,
            check=True,
        )


if __name__ == "__main__":
    transfer(*sys.argv[1:])
