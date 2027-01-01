"""Private-independent tests. No network, synthesis or rendering."""

import unittest, sys, json
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from handoff import quote_check
from mix import timing, guide
from storyboard import ROOT

sys.path.insert(0, str(ROOT))
from docker import pod
import cloud_bench, eli


class Forgotten(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(float(quote_check("3.6", ".1", 500)), 1)
        for args in [(3.7, 0.1, 500), (0.1, 0.1, 501), (0, 0, 500), (0.8, -0.4, 214)]:
            with self.assertRaises(ValueError):
                quote_check(*args)

    def test_marks(self):
        rows = guide()["slots"]
        self.assertEqual(len(rows), 9)
        self.assertEqual(sum(len(x["text"]) for x in rows), 428)
        self.assertTrue(all(a["end"] <= b["start"] for a, b in zip(rows, rows[1:])))
        for row in rows:
            text = row["text"]
            stamps = list(range(len(text)))
            data = dict(
                characters=list(text),
                character_start_times_seconds=stamps,
                character_end_times_seconds=stamps,
            )
            self.assertEqual(len(timing(row, data)), len(text.split()))
            data["characters"][0] = "X"
            with self.assertRaises(ValueError):
                timing(row, data)

    def test_encrypted_only(self):
        args = ["forgotten-01", "--scene", "forgotten"]
        with patch.object(
            pod, "storage", return_value=nullcontext("locked")
        ), patch.object(pod.sp, "run") as run, patch.object(pod, "complete"), patch(
            "sys.stderr"
        ), patch.dict(
            "os.environ", {}, clear=True
        ):
            for flags, vault in [
                ([], None),
                (["--renderer", "cpu"], object()),
                (["--frames", "150"], object()),
                (["--encoder", "nvenc"], object()),
                (["--stop"], object()),
            ]:
                with self.assertRaises(SystemExit):
                    pod.job(args + flags, vault)
            run.assert_not_called()
            pod.job(args, object())
            self.assertEqual(
                run.call_args.args[0][3:9],
                ["optix", "--frames", "1200", "--scene", "forgotten", "--encoder"],
            )

    def test_no_draft(self):
        with TemporaryDirectory() as folder, patch.object(
            cloud_bench, "finish", return_value={}
        ) as render, patch.dict("os.environ", {"TOWN_ALLOW_DRAFT": "1"}):
            root = Path(folder)
            d = root / "local/forgotten/master"
            d.mkdir(parents=True)
            scene = d / "Silent.blend"
            scene.write_bytes(b"local test only")
            mix = d / "dialogue.wav"
            mix.write_bytes(b"local test only")
            record = dict(
                shot="forgotten",
                visual_standard=eli.STYLE,
                frames=1200,
                rig_sha256=eli.RIG_SHA,
                scene_sha256=eli.sha(scene),
                mix_sha256=eli.sha(mix),
            )
            with patch.object(cloud_bench.eli, "ROOT", root), patch("builtins.print"):
                for pending, ready in [(9, True), (0, False), (0, True)]:
                    (d / "timing.json").write_text(
                        json.dumps(dict(record, pending_voices=pending, music=ready))
                    )

                    def start():
                        cloud_bench.measure(
                            root / f"out-{pending}-{ready}",
                            "optix",
                            1200,
                            "x264",
                            4,
                            "forgotten",
                        )

                    if pending or not ready:
                        with self.assertRaisesRegex(ValueError, "Forgotten"):
                            start()
                        render.assert_not_called()
                    else:
                        start()
                self.assertEqual(
                    render.call_args.args[:4],
                    (scene, root / f"out-{pending}-{ready}", "optix", 1200),
                )
                preset = render.call_args.args[4]
                self.assertEqual(
                    [
                        preset[k]
                        for k in ("width", "height", "fps", "samples", "bounces", "crf")
                    ],
                    [540, 960, 30, 36, 3, 8],
                )


if __name__ == "__main__":
    unittest.main()
