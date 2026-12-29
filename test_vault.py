import json
import os
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from docker import pod, vault


class EncryptedStorage(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.mount = Path(work.name) / "volume"
        self.mount.mkdir()
        self.mount.chmod(0o777)
        self.src = Path(work.name) / "source"
        self.src.mkdir()
        self.video = secrets.token_bytes(2000)
        (self.src / "Dialogue.mp4").write_bytes(self.video)
        (self.src / "results.json").write_text('{"private": "sensitive data"}')
        self.key = secrets.token_hex(32)
        self.v = vault.Vault(self.mount, self.key)
        self.store = self.mount / vault.DIRECTORY

    def save(self, name="demo"):
        with self.v.writer(name) as root:
            self.v.save(root, self.src, name)
        return self.store / self.v.job_id(name)

    def test_untrusted_modes_no_plaintext_and_restart(self):
        self.store.mkdir()
        self.store.chmod(0o777)
        with (
            patch("os.fchown", side_effect=PermissionError),
            patch("os.fchmod", side_effect=PermissionError),
        ):
            self.save()
        self.assertEqual(self.store.stat().st_mode & 0o777, 0o777)
        for file in self.mount.rglob("*"):
            if file.is_file():
                data = file.read_bytes()
                for value in (self.video, b"sensitive data", self.key.encode()):
                    self.assertNotIn(value, data)
        again = vault.Vault(self.mount, self.key)
        self.assertEqual(again.download("demo", "Dialogue.mp4"), self.video)
        self.assertEqual(
            json.loads(again.download("demo", "manifest.json"))["Dialogue.mp4"],
            pod.digest(self.src / "Dialogue.mp4"),
        )
        with self.assertRaises(FileExistsError):
            self.save()

    def test_bad_key_no_downgrade(self):
        self.save()
        for bad in ["", "x" * 64, "ab" * 31]:
            with self.assertRaises(ValueError):
                vault.Vault(self.mount, bad)
        other = vault.Vault(self.mount, secrets.token_hex(32))
        with self.assertRaises(OSError):
            other.download("demo", "Dialogue.mp4")
        with self.assertRaises(OSError), other.writer("next"):
            self.fail()
        with (
            patch.object(pod, "drop_privileges"),
            patch.object(pod, "is_fuse", return_value=True),
            patch.object(pod, "job") as job,
            patch("sys.argv", ["town", "job", "demo"]),
        ):
            for mode, key in [
                ("private", ""),
                ("encrypted", ""),
                ("encrypted", self.key),
            ]:
                with (
                    patch.dict(
                        os.environ,
                        TOWN_STORAGE=mode,
                        TOWN_STORAGE_KEY=key,
                        TOWN_DOWNLOAD_TOKEN=self.key,
                    ),
                    self.assertRaises(SystemExit),
                ):
                    pod.main()
            job.assert_not_called()

    def test_cross_job_substitution_and_incomplete(self):
        first = self.save()
        second = self.save("second")
        (first / "Dialogue.mp4.enc").write_bytes(
            (second / "Dialogue.mp4.enc").read_bytes()
        )
        with self.assertRaises(OSError):
            self.v.download("demo", "Dialogue.mp4")
        (second / "manifest.json.enc").unlink()
        with self.assertRaises(OSError):
            self.v.download("second", "Dialogue.mp4")

    def test_refuse_links(self):
        self.store.symlink_to(self.src)
        with self.assertRaises(OSError):
            self.save()
        self.store.unlink()
        dest = self.save()
        path = dest / "Dialogue.mp4.enc"
        path.unlink()
        path.symlink_to(self.src / "Dialogue.mp4")
        with self.assertRaises(OSError):
            self.v.download("demo", "Dialogue.mp4")
        (self.store / ".lock").unlink()
        (self.store / ".lock").symlink_to(self.src / "Dialogue.mp4")
        with self.assertRaises(OSError):
            self.save("second")

    def test_lock_and_sync_required(self):
        with self.v.writer(), self.assertRaises(BlockingIOError), self.v.writer():
            self.fail()
        with patch("os.fsync", side_effect=OSError), self.assertRaises(OSError):
            self.save()

    def test_stop_after_recheck_only(self):
        def modify(_):
            target = self.store / self.v.job_id("changed") / "results.json.enc"
            target.write_bytes(b"edited")

        with (
            patch.object(pod, "persistent", return_value=True),
            patch.object(pod, "stop_pod") as stop,
            self.v.writer() as root,
        ):
            with (
                patch.object(pod.time, "sleep", side_effect=modify),
                self.assertRaises(OSError),
            ):
                pod.complete(
                    self.src,
                    self.store,
                    "changed",
                    ("id", "fake"),
                    1,
                    vault=self.v,
                    root=root,
                )
            stop.assert_not_called()
            pod.complete(
                self.src, self.store, "good", ("id", "fake"), vault=self.v, root=root
            )
            stop.assert_called_once_with("id", "fake")

    def test_private_mode_refuses_ignored_chmod(self):
        (self.mount / "town-results").mkdir()
        (self.mount / "town-results").chmod(0o777)
        with patch("os.fchmod"), self.assertRaises(PermissionError):
            pod.provision(self.mount, os.getuid(), os.getgid())
