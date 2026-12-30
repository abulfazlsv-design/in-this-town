"""Verify the GPU handoff without invoking a renderer or a Pod."""

import json
import os
import unittest
from contextlib import nullcontext
from unittest.mock import patch

from dialogue import eli
from docker import pod


class Hello(unittest.TestCase):
    def test_animation_contract(self):
        shot = eli.ROOT / "shots/hello/Hello.blend"
        eli.check_scene_file(shot)
        data = json.loads(shot.with_name("timing.json").read_text())
        self.assertEqual(data["rig_sha256"], eli.sha(eli.rig_source()))
        self.assertEqual(
            (data["frames"], data["fps"], data["renderer"]), (150, 30, "optix")
        )
        self.assertTrue(data["closed_mouths"])
        self.assertEqual(data["projected_face_frames"]["Eli"], 150)
        self.assertLess(data["max_planted_drift"], 0.0001)
        self.assertTrue(all(v > 0 for v in data["closed_eye_frames"].values()))

    def test_job_routes_through_encrypted_result_path(self):
        vault = object()
        with (
            patch.dict(os.environ, {}, clear=True),
            patch.object(pod, "storage", return_value=nullcontext("locked")),
            patch.object(pod.sp, "run") as run,
            patch.object(pod, "complete") as done,
        ):
            pod.job(["wave-01", "--scene", "hello", "--renderer", "optix"], vault)
            cmd = run.call_args.args[0]
            self.assertEqual(cmd[1], "dialogue/cloud_bench.py")
            self.assertEqual(
                cmd[3:],
                [
                    "optix",
                    "--frames",
                    "150",
                    "--scene",
                    "hello",
                    "--encoder",
                    "x264",
                    "--workers",
                    "4",
                ],
            )
            self.assertEqual(done.call_args.kwargs, {"vault": vault, "root": "locked"})

    def test_reject_other_jobs_before_storage(self):
        with patch.object(pod, "storage") as opened, patch("sys.stderr"):
            for extra in [
                ["--frames", "1"],
                ["--renderer", "cpu"],
                ["--renderer", "eevee"],
                ["--script", "other.json"],
            ]:
                with self.assertRaises(SystemExit):
                    pod.job(["wave", "--scene", "hello", *extra], None)
            opened.assert_not_called()
