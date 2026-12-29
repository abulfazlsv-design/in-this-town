import http.client
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

from docker import pod


class Safety(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = self.root / "source"
        self.src.mkdir()
        (self.src / "Dialogue.mp4").write_bytes(b"test video")
        (self.src / "results.json").write_text("{}")
        pod.provision(self.root, os.getuid(), os.getgid())
        self.store = self.root / "town-results"

    def test_existing_volume_is_private_and_dedicated(self):
        original = self.root.stat().st_mode
        (self.root / "mine").write_text("ok")
        pod.provision(self.root, os.getuid(), os.getgid())
        self.assertEqual(self.root.stat().st_mode, original)
        self.assertEqual(self.store.stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.root / "mine").read_text(), "ok")

    def test_symlink_is_not_provisioned(self):
        self.store.rmdir()
        self.store.symlink_to(self.src)
        with self.assertRaises(OSError):
            pod.provision(self.root, os.getuid(), os.getgid())

    def test_verify_then_stop_only_current_pod(self):
        with patch.object(pod, "persistent", return_value=True), patch(
            "http.client.HTTPSConnection"
        ) as ctor:
            conn = ctor.return_value
            conn.getresponse.return_value.status = 204

            def check_saved(*args, **kwargs):
                self.assertEqual(
                    (self.store / "demo/Dialogue.mp4").read_bytes(), b"test video"
                )
                self.assertTrue((self.store / "demo/manifest.json").is_file())

            conn.request.side_effect = check_saved
            pod.complete(self.src, self.store, "demo", ("test01", "fake"))
            ctor.assert_called_once_with("api.runpod.io", timeout=10)
            self.assertEqual(
                conn.request.call_args.args, ("POST", "/v2/pods/test01/action")
            )
            self.assertEqual(
                json.loads(conn.request.call_args.kwargs["body"]), {"action": "stop"}
            )
            with self.assertRaises(FileExistsError):
                pod.complete(self.src, self.store, "demo", ("test01", "fake"))
            self.assertEqual(conn.request.call_count, 1)

    def test_fail_closed(self):
        with patch.object(pod, "stop_pod") as stop:
            pod.complete(self.src, self.store, "nostop")
            with patch.object(pod, "persistent", return_value=False), self.assertRaises(
                RuntimeError
            ):
                pod.complete(self.src, self.store, "missing", ("id", "fake"))
            with patch.object(pod, "sync_dir", side_effect=OSError), self.assertRaises(
                OSError
            ):
                pod.complete(self.src, self.store, "bad", ("id", "fake"))
            self.assertFalse((self.store / "bad").exists())
            with patch.object(pod, "persistent", return_value=True), patch.object(
                pod.time,
                "sleep",
                side_effect=lambda n: (self.store / "edited/Dialogue.mp4").write_bytes(
                    b"changed"
                ),
            ), self.assertRaises(RuntimeError):
                pod.complete(self.src, self.store, "edited", ("id", "fake"), 1)
            (self.src / "Dialogue.mp4").unlink()
            with self.assertRaises(OSError):
                pod.complete(self.src, self.store, "absent", ("id", "fake"))
            stop.assert_not_called()

    def test_stop_api_error(self):
        with patch("http.client.HTTPSConnection") as ctor:
            ctor.return_value.getresponse.return_value.status = 403
            with self.assertRaisesRegex(RuntimeError, "403"):
                pod.stop_pod("test01", "fake")
            with self.assertRaises(ValueError):
                pod.stop_pod("../../other", "fake")

    def test_browser(self):
        pod.store_results(self.src, self.store, "demo")
        token = "a" * 42
        with self.assertRaises(ValueError):
            pod.handler(self.store, "short")
        (self.store / "escape").symlink_to(self.src)
        with patch.dict(os.environ, {"RUNPOD_POD_ID": "test"}), pod.ThreadingHTTPServer(
            ("127.0.0.1", 0), pod.handler(self.store, token)
        ) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()

            def request(
                path="/download",
                method="POST",
                code=token,
                job="demo",
                file="Dialogue.mp4",
                proto="https",
            ):
                client = http.client.HTTPConnection(*server.server_address, timeout=4)
                try:
                    client.request(
                        method,
                        path,
                        body=urlencode(dict(job=job, token=code, file=file)),
                        headers={
                            "Content-Type": "application/x-www-form-urlencoded",
                            "X-Forwarded-Proto": proto,
                        },
                    )
                    res = client.getresponse()
                    return res.status, res.read()
                finally:
                    client.close()

            try:
                self.assertEqual(request("/", "GET")[0], 200)
                self.assertEqual(request(), (200, b"test video"))
                self.assertEqual(request(code="bad")[0], 403)
                self.assertEqual(request(proto="http")[0], 403)
                self.assertEqual(request(job="escape")[0], 404)
                self.assertEqual(request(job="../source")[0], 404)
                self.assertEqual(request(file="../.env")[0], 404)
                self.assertEqual(request("/demo/Dialogue.mp4", "GET")[0], 404)
                (self.store / "demo/Dialogue.mp4").unlink()
                (self.store / "demo/Dialogue.mp4").symlink_to(self.src / "Dialogue.mp4")
                self.assertEqual(request()[0], 404)
            finally:
                server.shutdown()
                thread.join()
