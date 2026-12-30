"""Offline checks for the episode. No user audio, network or rendering required."""

from contextlib import nullcontext
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from dialogue import eli, render_job
from docker import pod
from shots.last100 import story

with patch.object(sys, "path", [str(eli.ROOT / "dialogue"), *sys.path]):
    import cloud_bench

SCENE = eli.ROOT / "shots/last100/Silent.blend"


class Last100(unittest.TestCase):
    def test_all_words_and_pop(self):
        plan = story.schedule()
        self.assertEqual(len(plan["words"]), 36)
        self.assertEqual((plan["impact"], plan["reveal"]), (125, 376))
        self.assertEqual(story.counter(1, 9, plan["meme"]), (9, 1))
        for i, f in enumerate(plan["meme"]):
            n, scale = story.counter(f, 9, plan["meme"])
            self.assertEqual(n, 8 - i)
            self.assertGreater(scale, 1)
        spans = list(story.captions(plan))
        self.assertEqual(
            [start for start, *_ in spans], plan["meme"] + plan["narration"]
        )
        self.assertEqual([words[j] for _, _, words, j in spans], plan["words"])
        self.assertLess(spans[8][1], 151)
        self.assertGreaterEqual(spans[9][0], 151)
        with self.assertRaises(ValueError):
            story.schedule([0.04] * 9)

    def test_saved_scene_and_blender_arguments(self):
        eli.check_scene_file(SCENE)
        record = json.loads(SCENE.with_name("timing.json").read_text())
        self.assertEqual(record["rig_sha256"], eli.sha(eli.rig_source()))
        self.assertEqual(record["checked_frames"], 450)
        self.assertEqual(record["packed_audio_public"], 0)
        self.assertLess(record["max_planted_drift"], 0.0001)
        with (
            TemporaryDirectory() as work,
            patch.object(render_job.sp, "Popen", side_effect=InterruptedError) as proc,
        ):
            with self.assertRaises(InterruptedError):
                render_job.render(SCENE, Path(work), "optix", 450)
            cmd = proc.call_args.args[0]
            self.assertEqual(
                cmd[cmd.index("-s") :], ["-s", "1", "-e", "450", "-a", "--", "optix"]
            )

    def test_no_fallback_to_silence(self):
        with TemporaryDirectory() as work, patch.object(cloud_bench, "finish") as start:
            root = Path(work)
            file = root / "test.wav"
            with patch.dict(os.environ, {"TOWN_EPISODE_AUDIO": str(file)}):
                with self.assertRaisesRegex(ValueError, "Saknar privat mix"):
                    cloud_bench.measure(root / "missing", "optix", 450, shot="last100")
                file.write_bytes(b"wrong file")
                with self.assertRaisesRegex(ValueError, "Fel ljudmix"):
                    cloud_bench.measure(root / "invalid", "optix", 450, shot="last100")
            start.assert_not_called()

    def test_limits_and_vault(self):
        with patch.object(pod, "storage") as storage, patch("sys.stderr"):
            for options, vault in [
                ([], None),
                (["--renderer", "cpu"], object()),
                (["--frames", "449"], object()),
                (["--frames", "451"], object()),
            ]:
                with self.assertRaises(SystemExit):
                    pod.job(["words", "--scene", "last100", *options], vault)
            with self.assertRaises(SystemExit):
                pod.job(["static", "--frames", "450"], object())
            storage.assert_not_called()

    def test_job_routes_through_encrypted_pipeline(self):
        vault = object()
        with (
            patch.dict(os.environ, {}, clear=True),
            patch.object(pod, "storage", return_value=nullcontext("locked")),
            patch.object(pod.sp, "run") as run,
            patch.object(pod, "complete") as done,
        ):
            pod.job(["words", "--scene", "last100"], vault)
            cmd = run.call_args.args[0]
            self.assertEqual(
                cmd[3:],
                [
                    "optix",
                    "--frames",
                    "450",
                    "--scene",
                    "last100",
                    "--encoder",
                    "x264",
                    "--workers",
                    "4",
                ],
            )
            self.assertEqual(done.call_args.kwargs, {"vault": vault, "root": "locked"})
