"""Offline checks for episode timing and the 4090 handoff. No Pod, GPU or paid calls."""

import unittest, json, sys
from contextlib import nullcontext
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import audio, controller, eli, cloud_bench

sys.path.insert(0, str(audio.ROOT))
from docker import pod


class Fluffy(unittest.TestCase):
    def test_cues(self):
        rows = list(audio.lines())
        self.assertEqual(len(rows), 12)
        self.assertEqual(sum(r["speaker"] == "Narrator" for r in rows), 7)
        self.assertTrue(all(r["end"] <= t["start"] for r, t in zip(rows, rows[1:])))
        self.assertTrue(all(r["start"] >= 9 or r["end"] <= 2 for r in rows))
        self.assertLessEqual(rows[-1]["end"], 50)
        meta = json.loads((audio.D / "timing.json").read_text())
        eli.check_scene_file(audio.D / "Silent.blend")
        self.assertEqual(
            (meta["shot"], meta["pending_voices"], meta["frames"], meta["fps"]),
            ("fluffy", 12, 1500, 30),
        )

    def test_missing_voices(self):
        with TemporaryDirectory() as d, patch.object(
            audio, "HOME", Path(d)
        ), patch.object(audio, "SOURCES", {}), patch.object(
            controller.sp, "run"
        ) as command:
            with self.assertRaisesRegex(ValueError, "Missing timestamp responses"):
                controller.finalize()
            command.assert_not_called()
            self.assertFalse((Path(d) / "master").exists())

    def test_command(self):
        job = ["fluffy-01", "--scene", "fluffy"]
        with patch.object(
            pod, "storage", return_value=nullcontext("encrypted")
        ), patch.object(pod.sp, "run") as launch, patch.object(pod, "complete"), patch(
            "sys.stderr"
        ), patch.dict(
            "os.environ", {}, clear=True
        ):
            for args, vault in [
                ([], None),
                (["--frames", "1200"], object()),
                (["--encoder", "nvenc"], object()),
                (["--renderer", "cpu"], object()),
            ]:
                with self.assertRaises(SystemExit):
                    pod.job(job + args, vault)
            launch.assert_not_called()
            pod.job(job, object())
            self.assertEqual(
                launch.call_args.args[0][3:10],
                ["optix", "--frames", "1500", "--scene", "fluffy", "--encoder", "x264"],
            )

    def test_master_only(self):
        with TemporaryDirectory() as tmp, patch.object(
            cloud_bench, "finish", return_value={}
        ) as finish, patch.dict("os.environ", {"TOWN_ALLOW_DRAFT": "1"}):
            root = Path(tmp)
            source = root / "local/fluffy/master"
            source.mkdir(parents=True)
            scene = source / "Silent.blend"
            mix = source / "dialogue.wav"
            scene.write_bytes(b"command test")
            mix.write_bytes(b"audio placeholder for mock only")
            meta = json.loads((audio.D / "timing.json").read_text())
            meta.update(scene_sha256=eli.sha(scene), mix_sha256=eli.sha(mix))
            with patch.object(eli, "ROOT", root), patch("builtins.print"):
                for idx, (pending, music) in enumerate(
                    ((12, True), (0, False), (0, True))
                ):
                    (source / "timing.json").write_text(
                        json.dumps(dict(meta, pending_voices=pending, music=music))
                    )
                    args = (root / str(idx), "optix", 1500, "x264", 4, "fluffy")
                    if idx < 2:
                        with self.assertRaisesRegex(ValueError, "Fluffy"):
                            cloud_bench.measure(*args)
                        finish.assert_not_called()
                    else:
                        cloud_bench.measure(*args)
            self.assertEqual(
                finish.call_args.args[:4], (scene, root / "2", "optix", 1500)
            )
            p = finish.call_args.args[4]
            self.assertEqual(
                [
                    p[k]
                    for k in (
                        "width",
                        "height",
                        "fps",
                        "samples",
                        "bounces",
                        "crf",
                        "smooth",
                    )
                ],
                [540, 960, 30, 36, 3, 8, True],
            )


if __name__ == "__main__":
    unittest.main()
