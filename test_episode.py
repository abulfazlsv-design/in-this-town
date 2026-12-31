"""Offline checks for the 120 second edition. No private files, rendering or network."""

from contextlib import nullcontext
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from dialogue import eli, render_job
from docker import pod
from shots.last100.episode import script, fetch
from shots.last100 import story

with patch.object(sys, "path", [str(eli.ROOT / "dialogue"), *sys.path]):
    import cloud_bench

D = eli.ROOT / "shots/last100/episode"
SCENE = D / "Silent.blend"


class Film(unittest.TestCase):
    def test_verified_download(self):
        meta = json.loads((D / "timing.json").read_text())
        self.assertEqual(meta["pending_voices"], 0)
        self.assertEqual(meta["checked_mouth_frames"], 12 * 3600)
        self.assertLess(meta["max_ankle_drift"], 0.00015)
        self.assertGreater(meta["facade_gap"], 0.25)
        report = json.dumps(
            dict(scene_sha256=meta["scene_sha256"], frames=3600, method="optix")
        ).encode()
        raw = b"fixture"
        manifest = json.dumps(
            {
                "Dialogue.mp4": hashlib.sha256(raw).hexdigest(),
                "results.json": hashlib.sha256(report).hexdigest(),
            }
        ).encode()
        with (
            TemporaryDirectory() as work,
            patch.object(fetch, "HTTPSConnection") as connector,
        ):
            dest = Path(work) / "movie.mp4"
            response = connector.return_value.getresponse.return_value
            response.status = 200
            for final in [b"wrong", raw]:
                payload = [manifest, report, final]
                response.getheader.side_effect = [str(len(r)) for r in payload]
                response.read.side_effect = payload
                args = ("testpod", "last100", "x" * 32, dest)
                if final != raw:
                    with self.assertRaises(ValueError):
                        fetch.collect(*args)
                    self.assertFalse(dest.exists())
                else:
                    fetch.collect(*args)
                    self.assertEqual(dest.read_bytes(), raw)
                    with self.assertRaises(FileExistsError):
                        fetch.collect(*args)

    def test_schedule(self):
        slots = script.slots()
        with (D / "recordings.csv").open(encoding="utf-8-sig") as file:
            table = list(csv.reader(file, delimiter=";"))[1:]
        self.assertEqual(
            [(r[0], r[-1]) for r in table], [(s["file"], s["text"]) for s in slots]
        )
        self.assertEqual(len(slots), 13)
        self.assertEqual(sum(r["role"] == "Narrator" for r in slots), 9)
        end = 15
        for row in slots:
            self.assertLessEqual(end, row["start"])
            end = row["end"]
            starts = script.provisional(row)
            self.assertEqual(len(set(starts)), len(row["text"].split()))
            self.assertLess(max(starts), script.frame(end))
        self.assertLessEqual(end, 120)
        self.assertEqual(len(dict(script.CUTS)), 52)
        self.assertEqual(script.CUTS, sorted(script.CUTS))

    def test_ledger(self):
        events = {"Crowd": story.schedule()["meme"]}
        for row in script.slots():
            if row["role"] != "Narrator":
                events[row["role"]] = script.provisional(row)

        def n(k, t):
            return script.balance(k, script.frame(t), events)

        for k, onsets in events.items():
            for f in onsets:
                self.assertEqual(
                    script.balance(k, f - 1, events) - script.balance(k, f, events), 1
                )
        self.assertEqual(n("Crowd", 4), 0)
        self.assertEqual(n("Prince", 9), 8472193)
        self.assertEqual(
            [n("Eli", t) for t in (69, 74, 90, 91, 110, 111, 119)],
            [0, 5000000, 100, 1, 1, 1000001, 999998],
        )
        self.assertEqual(
            [n("Mother", t) for t in (70, 74, 90, 91, 104)], [5000001, 1, 1, 100, 95]
        )
        self.assertEqual(n("Jay", 119), 7355692)

    def test_checked_bake(self):
        eli.check_scene_file(SCENE)
        record = json.loads((D / "timing.json").read_text())
        self.assertEqual(record["rig_sha256"], eli.sha(eli.rig_source()))
        self.assertEqual(
            (record["frames"], record["omitted"], record["packed_audio_public"]),
            (3600, 0, 0),
        )
        with (
            TemporaryDirectory() as work,
            patch.object(render_job.sp, "Popen", side_effect=InterruptedError) as proc,
        ):
            with self.assertRaises(InterruptedError):
                render_job.render(SCENE, Path(work), "optix", 3600)
            self.assertEqual(
                proc.call_args.args[0][-7:],
                ["-s", "1", "-e", "3600", "-a", "--", "optix"],
            )

    def test_full_job(self):
        vault = object()
        with (
            patch.dict(os.environ, {}, clear=True),
            patch.object(pod, "storage", return_value=nullcontext("locked")) as store,
            patch.object(pod.sp, "run") as run,
            patch.object(pod, "complete") as done,
            patch("sys.stderr"),
        ):
            args = ["words", "--scene", "last100-full"]
            for flags, key in [
                ([], None),
                (["--renderer", "cpu"], vault),
                (["--frames", "450"], vault),
            ]:
                with self.assertRaises(SystemExit):
                    pod.job(args + flags, key)
            store.assert_not_called()
            pod.job(args, vault)
            self.assertEqual(
                run.call_args.args[0][3:],
                [
                    "optix",
                    "--frames",
                    "3600",
                    "--scene",
                    "last100-full",
                    "--encoder",
                    "x264",
                    "--workers",
                    "4",
                ],
            )
            self.assertEqual(done.call_args.kwargs, dict(vault=vault, root="locked"))

    def test_no_accidental_draft(self):
        with (
            TemporaryDirectory() as temp,
            patch.object(cloud_bench, "finish", return_value={}) as start,
            patch.dict(os.environ, {}, clear=True),
        ):
            root = Path(temp)
            mix = root / "voice.wav"
            os.environ["TOWN_EPISODE_AUDIO"] = str(mix)

            def job(name):
                cloud_bench.measure(
                    root / name, "optix", 3600, "x264", 4, "last100-full"
                )

            if json.loads((D / "timing.json").read_text())["pending_voices"]:
                with self.assertRaisesRegex(ValueError, "arbetsmix"):
                    job("final")
            os.environ["TOWN_ALLOW_DRAFT"] = "1"
            mix.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "Fel ljudmix"):
                job("bad")
            start.assert_not_called()
            with (
                patch.object(
                    cloud_bench.eli,
                    "sha",
                    side_effect=lambda path: (
                        json.loads((D / "timing.json").read_text())["mix_sha256"]
                        if path.name == "dialogue.wav"
                        else eli.sha(path)
                    ),
                ),
                patch("builtins.print"),
            ):
                job("good")
            self.assertEqual(
                start.call_args.args[:4], (SCENE, root / "good", "optix", 3600)
            )
            self.assertEqual(start.call_args.args[4]["samples"], 36)
