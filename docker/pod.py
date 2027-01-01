#!/usr/bin/python3 -I
"""Runpod container entrypoint. No paid actions, no GPU allocation, no automatic job at boot."""

import argparse
import fcntl
import hashlib
import http.client
import json
import os
import re
import secrets
import shutil
import signal
import stat
import subprocess as sp
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

if __package__:
    from .vault import Vault
else:
    from town_vault import Vault

MOUNT = Path("/workspace")
STORE = MOUNT / "town-results"
ROOT = Path("/opt/town")
FILES = {
    "Dialogue.mp4": "video/mp4",
    "results.json": "application/json",
    "manifest.json": "application/json",
}
JOB = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,62}")
DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def persistent(path):
    # ismount() alone misses bind mounts. Reject container layers and tmpfs.
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        record, fs = line.split(" - ", 1)
        if record.split()[4] == str(path) and fs.split()[0] not in {
            "tmpfs",
            "ramfs",
            "squashfs",
            "rootfs",
        }:
            # A named volume on a rootless Docker host may itself be backed
            # by overlay. Only accept that case for an explicit Docker volume.
            return fs.split()[0] != "overlay" or (
                "/volumes/" in record.split()[3]
                and record.split()[3].endswith("/_data")
            )
    return False


def is_fuse(path):
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        record, fs = line.split(" - ", 1)
        if record.split()[4] == str(path) and fs.split()[0].startswith("fuse"):
            return True
    return False


def require_private(meta, uid):
    if meta.st_uid != uid or stat.S_IMODE(meta.st_mode) != 0o700:
        raise PermissionError(
            "Resultatmappen är inte privat. Använd krypterad lagring."
        )


def provision(mount, uid, gid):
    """Touch only our private directory. Never chown a volume or follow a symlink."""
    parent = os.open(mount, DIR)
    try:
        try:
            os.mkdir(STORE.name, 0o700, dir_fd=parent)
        except FileExistsError:
            pass
        fd = os.open(STORE.name, DIR, dir_fd=parent)
        try:
            owner = os.fstat(fd)
            if owner.st_uid != uid:
                if owner.st_uid != 0 or os.listdir(fd):
                    raise PermissionError(
                        "Befintlig resultatmapp ägs av annan användare"
                    )
                os.fchown(fd, uid, gid)
            if stat.S_IMODE(os.fstat(fd).st_mode) != 0o700:
                os.fchmod(fd, 0o700)
            require_private(os.fstat(fd), uid)
        finally:
            os.close(fd)
    finally:
        os.close(parent)


def drop_privileges(command, mode):
    os.umask(0o077)
    if os.getuid() == 0:
        if (
            command in ("serve", "job", "submit", "storage-check")
            and mode == "private"
            and not os.getenv("TOWN_STORAGE_KEY")
            and MOUNT.is_dir()
            and not is_fuse(MOUNT)
        ):
            try:
                provision(MOUNT, 10001, 10001)
            except OSError as exc:
                if command != "serve":
                    raise
                print(f"Lagringen behöver kontrolleras: {exc}", file=sys.stderr)
        os.setgroups([])
        os.setgid(10001)
        os.setuid(10001)
    os.environ.update(HOME="/home/render", USER="render", LOGNAME="render")
    os.chdir(ROOT)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sync_dir(path):
    fd = os.open(path, DIR)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def store_results(src, store, name):
    if not JOB.fullmatch(name) or store.is_symlink():
        raise ValueError("Ogiltigt jobbnamn")
    dst = store / name
    if dst.exists():
        raise FileExistsError(dst)
    manifest = {}
    staging = Path(tempfile.mkdtemp(prefix=".saving-", dir=store))
    for file in ("Dialogue.mp4", "results.json"):
        source = src / file
        if not source.is_file() or source.is_symlink() or not source.stat().st_size:
            raise OSError(file)
        manifest[file] = digest(source)
        with source.open("rb") as f, (staging / file).open("xb") as target:
            shutil.copyfileobj(f, target)
            target.flush()
            os.fsync(target.fileno())
    with (staging / "manifest.json").open("x") as f:
        json.dump(manifest, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    sync_dir(staging)
    staging.rename(dst)
    sync_dir(store)
    if json.loads((dst / "manifest.json").read_text()) != manifest or any(
        digest(dst / k) != v for k, v in manifest.items()
    ):
        raise OSError("Lagringskontrollen misslyckades")
    return dst


def stop_pod(pod, key):
    if not key or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", pod):
        raise ValueError("Pod-id eller Pod-nyckel saknas")
    client = http.client.HTTPSConnection("api.runpod.io", timeout=10)
    try:
        client.request(
            "POST",
            f"/v2/pods/{pod}/action",
            body=b'{"action":"stop"}',
            headers={
                "Authorization": "Bearer " + key,
                "Content-Type": "application/json",
            },
        )
        response = client.getresponse()
        if response.status not in (200, 204):
            raise RuntimeError(
                f"Runpod stop gav HTTP {response.status}. Kontrollera Pod manuellt."
            )
    finally:
        client.close()


def complete(src, store, name, credentials=None, grace=0, *, vault=None, root=None):
    if vault:
        saved = vault.save(root, src, name)
        dst = name
        print(f"Verifierat krypterat jobb {name}", flush=True)
    else:
        dst = store_results(src, store, name)
        saved = json.loads((dst / "manifest.json").read_text())
        print(f"Verifierat {dst}", flush=True)
    if credentials:
        if grace:
            print(f"Hämtningsfönster {grace} s före stopp", flush=True)
            time.sleep(grace)
        if not persistent(store.parent):
            raise RuntimeError("Volymen saknas, stoppar inte")
        if vault:
            vault.verify(name, saved)
        elif any(digest(dst / f) != value for f, value in saved.items()):
            raise RuntimeError("Resultatet ändrades, stoppar inte")
        stop_pod(*credentials)
        print("Runpod har tagit emot stoppbegäran.", flush=True)
    return dst


FORM = """<!doctype html><html lang="sv"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>In This Town · Hämtning</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5ff;color:#151732;font:16px/1.5 system-ui}
main{width:min(92%,420px);margin:7vh auto;background:white;border-radius:20px;padding:32px;box-shadow:0 12px 50px #24287312}
small{font-weight:bold;letter-spacing:.09em;color:#5347bc}h1{font-size:26px;margin:6px 0}
input,select,button{display:block;width:100%;margin-top:5px;border:1px solid #c5cbde;padding:12px;border-radius:9px;font:inherit}
button{color:white;background:#483bba;border:0;font-weight:600;cursor:pointer}label{font-weight:500}
</style><main><small>IN THIS TOWN</small><h1>Hämta ditt jobb</h1>
<form action="/download" method="post" autocomplete="off">
<p><label>Jobbnamn <input required name="job" maxlength="63"></label></p>
<p><label>Hämtningskod <input required type="password" name="token"></label></p>
<p><label>Fil <select name="file"><option>Dialogue.mp4</option>
<option>results.json</option><option>manifest.json</option></select></label></p>
<button>Hämta</button></form></main></html>""".encode()


def handler(store, token, vault=None):
    # Bound memory used by authenticated, fully verified downloads.
    downloads = threading.BoundedSemaphore(1)
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        raise ValueError("Använd en slumpmässig hämtningskod på minst 32 tecken")

    class Download(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def setup(self):
            super().setup()
            self.connection.settimeout(30)

        def reply(self, size, kind, filename=None):
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(size))
            self.send_header("Cache-Control", "private, no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            if filename:
                self.send_header(
                    "Content-Disposition", f'attachment; filename="{filename}"'
                )
            self.end_headers()

        def parse_request(self):
            if not super().parse_request():
                return False
            if (
                os.environ.get("RUNPOD_POD_ID")
                and self.headers.get("X-Forwarded-Proto", "").split(",")[0] != "https"
            ):
                self.send_error(403)
                return False
            return True

        def do_GET(self):
            if self.path != "/":
                return self.send_error(404)
            self.reply(len(FORM), "text/html; charset=utf-8")
            self.wfile.write(FORM)

        def do_POST(self):
            if (
                self.path != "/download"
                or self.headers.get_content_type()
                != "application/x-www-form-urlencoded"
            ):
                return self.send_error(404)
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if not 0 < n <= 1024 or self.headers.get("Transfer-Encoding"):
                    return self.send_error(400)
                fields = parse_qs(
                    self.rfile.read(n).decode("ascii"),
                    strict_parsing=True,
                    max_num_fields=3,
                )
                provided = fields["token"][0].encode()
                job = fields["job"][0]
                file = fields["file"][0]
            except (ValueError, KeyError):
                return self.send_error(400)
            if not secrets.compare_digest(provided, token.encode()):
                return self.send_error(403)
            if not JOB.fullmatch(job) or file not in FILES:
                return self.send_error(404)
            if vault:
                if not downloads.acquire(blocking=False):
                    return self.send_error(503)
                try:
                    try:
                        data = vault.download(job, file)
                    except OSError:
                        return self.send_error(404)
                    self.reply(len(data), FILES[file], job + "-" + file)
                    self.wfile.write(data)
                finally:
                    downloads.release()
                return
            try:
                root = os.open(store, DIR)
                try:
                    require_private(os.fstat(root), os.getuid())
                    folder = os.open(job, DIR, dir_fd=root)
                    try:
                        fd = os.open(
                            file,
                            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                            dir_fd=folder,
                        )
                    finally:
                        os.close(folder)
                finally:
                    os.close(root)
            except OSError:
                return self.send_error(404)
            with os.fdopen(fd, "rb") as src:
                meta = os.fstat(fd)
                if not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1:
                    return self.send_error(404)
                self.reply(meta.st_size, FILES[file], job + "-" + file)
                shutil.copyfileobj(src, self.wfile)

    return Download


def serve(vault):
    token = os.environ.pop("TOWN_DOWNLOAD_TOKEN", "")
    if token and not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        print("Ogiltig kod. Hämtning avstängd.", file=sys.stderr)
        token = ""
    os.environ.pop("RUNPOD_API_KEY", None)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    if not token:
        print("Terminal redo. Webbserver avstängd, ingen hämtningskod.", flush=True)
        while True:
            signal.pause()
    with ThreadingHTTPServer(("0.0.0.0", 8080), handler(STORE, token, vault)) as server:
        print(
            "Hämtning på port 8080. Exponera endast via Runpods HTTPS-proxy.",
            flush=True,
        )
        server.serve_forever()


@contextmanager
def storage(vault, name=None):
    if not persistent(MOUNT):
        raise RuntimeError("Montera beständig lagring på /workspace")
    if vault:
        with vault.writer(name) as root:
            yield root
        return
    require_private(STORE.lstat(), os.getuid())
    if not STORE.is_dir() or STORE.is_symlink():
        raise PermissionError("Ogiltig resultatmapp")
    with (STORE / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if name and (STORE / name).exists():
            raise FileExistsError(name)
        with tempfile.NamedTemporaryFile(dir=STORE) as check:
            os.fsync(check.fileno())
            sync_dir(STORE)
        yield None


def job(argv, vault):
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--script", type=Path)
    source.add_argument(
        "--scene",
        choices=["hello", "last100", "last100-full", "forgotten", "fluffy"],
        help="Förberedda Eli V4-scener",
    )
    parser.add_argument(
        "--renderer", choices=["optix", "cuda", "cpu", "eevee"], default="optix"
    )
    parser.add_argument(
        "--encoder", choices=["x264", "veryfast", "nvenc"], default="x264"
    )
    parser.add_argument("--workers", type=int, choices=range(9), default=4)
    parser.add_argument("--frames", type=int)
    parser.add_argument("--stop", action="store_true")
    parser.add_argument("--grace", type=int, default=0)
    args = parser.parse_args(argv)
    limit = {
        "last100": 450,
        "last100-full": 3600,
        "forgotten": 1200,
        "fluffy": 1500,
    }.get(args.scene, 150)
    if args.frames is None:
        args.frames = limit
    if args.scene in ("forgotten", "fluffy") and (
        vault is None or args.encoder != "x264"
    ):
        parser.error(f"{args.scene.title()} kräver krypterad lagring och x264")
    if args.scene in ("last100", "last100-full") and vault is None:
        parser.error("last100 kräver krypterad lagring")
    if (
        not JOB.fullmatch(args.name)
        or not 1 <= args.frames <= limit
        or not 0 <= args.grace <= 600
    ):
        parser.error("Kontrollera namn, rutor och väntetid")
    if args.scene and (args.renderer != "optix" or args.frames != limit):
        parser.error(f"{args.scene} kräver OptiX och {limit} rutor")
    creds = None
    key = os.environ.pop("RUNPOD_API_KEY", "")
    pod = os.getenv("RUNPOD_POD_ID", "")
    os.environ.pop("TOWN_DOWNLOAD_TOKEN", None)
    if args.stop or os.getenv("TOWN_AUTO_STOP") == "1":
        if not key or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", pod):
            parser.error("Stopp kräver Pod-id och dess egen API-nyckel före start")
        creds = (pod, key)
    with storage(vault, args.name) as root:
        temp = Path(tempfile.mkdtemp(prefix="town-job-", dir="/tmp"))
        out = temp / "out"
        print(f"Arbetskopia {temp}", flush=True)
        if args.script:
            cmd = [
                "dialogue/produce.py",
                str(args.script),
                str(out),
                "--renderer",
                args.renderer,
            ]
        else:
            cmd = [
                "dialogue/cloud_bench.py",
                str(out),
                args.renderer,
                "--frames",
                str(args.frames),
            ]
            if args.scene:
                cmd.extend(["--scene", args.scene])
        sp.run(
            [
                sys.executable,
                *cmd,
                "--encoder",
                args.encoder,
                "--workers",
                str(args.workers),
            ],
            check=True,
        )
        complete(out, STORE, args.name, creds, args.grace, vault=vault, root=root)
        shutil.rmtree(temp)


def main():
    args = sys.argv[1:] or ["serve"]
    mode = os.getenv("TOWN_STORAGE", "private")
    drop_privileges(args[0], mode)
    secret = os.environ.pop("TOWN_STORAGE_KEY", "")
    vault = None
    if args[0] in ("serve", "submit", "job", "storage-check"):
        try:
            if mode == "encrypted":
                if secret and secrets.compare_digest(
                    secret.encode(), os.getenv("TOWN_DOWNLOAD_TOKEN", "").encode()
                ):
                    raise ValueError(
                        "Använd olika hemligheter för lagring och hämtning"
                    )
                vault = Vault(MOUNT, secret)
            elif mode != "private" or secret or is_fuse(MOUNT):
                raise ValueError(
                    "Kontrollera TOWN_STORAGE. FUSE kräver encrypted och separat TOWN_STORAGE_KEY."
                )
        except ValueError as exc:
            if args[0] != "serve":
                raise SystemExit(str(exc)) from None
            print(f"Lagring spärrad. {exc}", file=sys.stderr)
            os.environ.pop("TOWN_DOWNLOAD_TOKEN", None)
    if args[0] == "serve":
        serve(vault)
    elif args[0] == "storage-check":
        with storage(vault):
            print(f"Lagringsprov OK ({mode}), UID {os.getuid()}. Ingen rendering.")
    elif args[0] == "submit":
        # Independent of the browser PTY. tini reaps the child at container level.
        with tempfile.NamedTemporaryFile(
            prefix="town-", suffix=".log", delete=False, dir="/tmp"
        ) as log:
            env = os.environ.copy()
            if vault:
                env["TOWN_STORAGE_KEY"] = secret
            process = sp.Popen(
                args=["/usr/local/bin/town", "job", *args[1:]],
                env=env,
                start_new_session=True,
                stdin=sp.DEVNULL,
                stdout=log,
                stderr=sp.STDOUT,
            )
            print(f"Startade process {process.pid}. Följ jobbet med tail -f {log.name}")
    elif args[0] == "job":
        job(args[1:], vault)
    else:
        os.environ.pop("RUNPOD_API_KEY", None)
        os.environ.pop("TOWN_DOWNLOAD_TOKEN", None)
        os.execvp(args[0], args)


if __name__ == "__main__":
    main()
