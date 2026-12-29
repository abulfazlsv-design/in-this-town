import json
import unittest
import tempfile
import subprocess as sp
from pathlib import Path
from town import story, cues, prepare, edit


class Production(unittest.TestCase):
    def test_story(self):
        plan = story("min cykel", 3)
        self.assertIn("min cykel", plan["scenes"][0]["text"])
        self.assertEqual(plan["scenes"][0]["action"], "jump")
        self.assertEqual(plan, story("min cykel", 3))

    def test_alignment(self):
        self.assertEqual(
            cues(
                dict(
                    alignment=dict(
                        characters=list("Ma"),
                        character_start_times_seconds=[0, 0.1],
                        character_end_times_seconds=[0.1, 0.4],
                    )
                )
            ),
            [(0, 0.1, "A"), (0.1, 0.4, "D")],
        )

    def test_bad_timing(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            plan = story("lampan", 2)
            plan["timing"] = "bad.json"
            (base / "bad.json").write_text(
                '{"mouthCues":[{"start":2,"end":1,"value":"G"}]}'
            )
            with self.assertRaises(ValueError):
                prepare(plan, base)

    def test_local_voice_and_edit_without_movie(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            sp.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "anullsrc",
                    "-t",
                    "0.5",
                    str(base / "sound.wav"),
                ],
                check=True,
            )
            plan = story("lampan", 1)
            plan.update(voice="sound.wav", timing="cue.json")
            (base / "cue.json").write_text(
                json.dumps(dict(mouthCues=[dict(start=0, end=0.5, value="X")]))
            )
            job = prepare(plan, base)
            self.assertEqual(job["mouth"][0][2], "X")
            cmd = edit(base, 1, job["voice"])
            self.assertIn("0:v", cmd)
            self.assertIn("1:a:0", cmd)
            self.assertIn("scale=1080:1920,setsar=1,format=yuv420p", cmd)
