import json
from pathlib import Path
import tempfile
import unittest
import wave
from dialogue.timeline import envelope, mouth_at, line_at


class Dialogue(unittest.TestCase):
    def setUp(self):
        self.line = dict(
            start=1,
            end=2,
            mouth=[
                dict(start=0, end=0.1, value="X"),
                dict(start=0.1, end=0.3, value="A"),
                dict(start=0.3, end=0.5, value="E"),
                dict(start=0.5, end=1, value="X"),
            ],
        )

    def test_silence(self):
        for t in (0, 1.04, 1.5, 1.75, 2, 2.1):
            self.assertEqual(mouth_at(self.line, t), {})

    def test_mouth_transition(self):
        self.assertEqual(mouth_at(self.line, 1.2), {"A": 1})
        self.assertEqual(mouth_at(self.line, 1.4), {"E": 1})
        mix = mouth_at(self.line, 1.3)
        self.assertAlmostEqual(mix["E"], 0.5)
        self.assertAlmostEqual(mix["A"], 0.5)

    def test_cut_in_gap(self):
        other = dict(start=2.1, end=2.7)
        lines = [self.line, other]
        self.assertIs(line_at(lines, 2), self.line)
        self.assertIs(line_at(lines, 2.08), other)

    def test_presets_and_audio_clock(self):
        profiles = json.loads(
            Path(__file__).with_name("dialogue").joinpath("presets.json").read_text()
        )
        self.assertEqual(
            [profiles["portrait60"][k] for k in ("width", "height", "fps")],
            [1080, 1920, 60],
        )
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "clip.wav"
            with wave.open(str(file), "wb") as wav:
                wav.setparams((1, 2, 48000, 0, "NONE", "NONE"))
                wav.writeframes(bytes(96002))
            for p in profiles.values():
                self.assertEqual(envelope(file, p["fps"]), [0] * (p["fps"] + 1))
