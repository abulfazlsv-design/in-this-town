"""Authenticated result storage for mounts without trustworthy Unix permissions."""

import fcntl
import hashlib
import json
import os
import re
import secrets
import stat
from contextlib import contextmanager
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

DIRECTORY = "town-vault-v1"
DIR = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
LIMITS = {"Dialogue.mp4": 512 << 20, "results.json": 16 << 20, "manifest.json": 4096}
DATA = ("Dialogue.mp4", "results.json")
MARKER = b"town-vault-v1"
LOCK = ".lock"


def regular(fd):
    meta = os.fstat(fd)
    if not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1:
        raise OSError("Ogiltig fil på volymen")
    return meta.st_size


@contextmanager
def directory(parent, name, create=False):
    if create:
        os.mkdir(name, 0o700, dir_fd=parent)
        os.fsync(parent)
    fd = os.open(name, DIR, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def read_file(folder, name, limit):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(name, flags, dir_fd=folder), "rb") as src:
        size = regular(src.fileno())
        if not 0 < size <= limit:
            raise OSError("Ogiltig filstorlek")
        data = src.read(size + 1)
        if len(data) != size:
            raise OSError("Filen ändrades under läsning")
        return data


class Vault:
    """Only ciphertext reaches the mount. The manifest is written last."""

    def __init__(self, mount, key):
        if not re.fullmatch(r"[a-fA-F0-9]{64}", key):
            raise ValueError("TOWN_STORAGE_KEY kräver 64 slumpmässiga hextecken")
        self.mount = Path(mount)
        self.cipher = AESGCM(bytes.fromhex(key))

    @contextmanager
    def root(self, create=False):
        parent = os.open(self.mount, DIR)
        try:
            if create:
                try:
                    os.mkdir(DIRECTORY, 0o700, dir_fd=parent)
                except FileExistsError:
                    pass
                os.fsync(parent)
            with directory(parent, DIRECTORY) as fd:
                yield fd
        finally:
            os.close(parent)

    def write(self, folder, name, aad, data):
        nonce = secrets.token_bytes(12)
        encrypted = self.cipher.encrypt(nonce, data, aad)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        with os.fdopen(os.open(name, flags, 0o600, dir_fd=folder), "wb") as target:
            regular(target.fileno())
            target.write(nonce)
            target.write(encrypted)
            target.flush()
            os.fsync(target.fileno())
        os.fsync(folder)

    def read(self, folder, name, aad, limit):
        raw = read_file(folder, name, limit + 28)
        if len(raw) <= 28:
            raise OSError("Ofullständig krypterad fil")
        try:
            return self.cipher.decrypt(raw[:12], raw[12:], aad)
        except InvalidTag:
            raise OSError("Fel lagringsnyckel eller ändrad fil") from None

    @staticmethod
    def job_id(job):
        return hashlib.sha256(job.encode("ascii")).hexdigest()

    @staticmethod
    def context(job, file):
        return MARKER + b"/" + job.encode("ascii") + b"/" + file.encode("ascii")

    @contextmanager
    def writer(self, job=None):
        """Check storage before rendering. Keep the volume lock until completion."""
        with self.root(create=True) as root:
            flags = os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(LOCK, flags, 0o600, dir_fd=root), "r+b") as lock:
                regular(lock.fileno())
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                try:
                    marker = self.read(root, ".keycheck", MARKER, 64)
                except FileNotFoundError:
                    if set(os.listdir(root)) != {LOCK}:
                        raise OSError(
                            "Nyckelkontrollen saknas på en använd volym"
                        ) from None
                    self.write(root, ".keycheck", MARKER, MARKER)
                    marker = self.read(root, ".keycheck", MARKER, 64)
                if marker != MARKER:
                    raise OSError("Nyckelkontroll misslyckades")
                if job is not None:
                    try:
                        os.stat(self.job_id(job), dir_fd=root, follow_symlinks=False)
                    except FileNotFoundError:
                        pass
                    else:
                        raise FileExistsError("Jobbnamnet är redan reserverat")
                probe = ".probe-" + secrets.token_hex(16)
                with directory(root, probe, create=True) as folder:
                    sample = secrets.token_bytes(128)
                    self.write(folder, "test", probe.encode(), sample)
                    if self.read(folder, "test", probe.encode(), 128) != sample:
                        raise OSError("Lagringsprov misslyckades")
                    os.unlink("test", dir_fd=folder)
                os.rmdir(probe, dir_fd=root)
                os.fsync(root)
                yield root

    def save(self, root, src, job):
        manifest = {}
        with directory(root, self.job_id(job), create=True) as folder:
            source = os.open(src, DIR)
            try:
                for file in DATA:
                    data = read_file(source, file, LIMITS[file])
                    manifest[file] = hashlib.sha256(data).hexdigest()
                    self.write(folder, file + ".enc", self.context(job, file), data)
                    del data
            finally:
                os.close(source)
            self.write(
                folder,
                "manifest.json.enc",
                self.context(job, "manifest.json"),
                json.dumps(manifest, indent=2).encode(),
            )
        os.fsync(root)
        self.verify(job, manifest)
        return manifest

    def download(self, job, file):
        if file not in LIMITS:
            raise OSError("Otillåten fil")
        with self.root() as root, directory(root, self.job_id(job)) as folder:

            def load(path):
                return self.read(
                    folder, path + ".enc", self.context(job, path), LIMITS[path]
                )

            manifest = load("manifest.json")
            if file == "manifest.json":
                return manifest
            data = load(file)
            if hashlib.sha256(data).hexdigest() != json.loads(manifest).get(file):
                raise OSError("Kontrollsumman stämmer inte")
            return data

    def verify(self, job, expected):
        for file in DATA:
            if hashlib.sha256(self.download(job, file)).hexdigest() != expected[file]:
                raise OSError("Lagringskontrollen misslyckades")
