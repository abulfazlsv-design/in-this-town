import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dialogue import eli
from dialogue.eli_mouth import mouth_scale
from dialogue.render_job import render
from dialogue.speech import VOICES


class EliStandard(unittest.TestCase):
    def test_exact_sources_and_exclusive_cast(self):
        self.assertEqual(
            set((eli.ROOT / "assets").glob("*.blend")), {eli.source(), eli.rig_source()}
        )
        self.assertEqual(eli.sha(eli.REFERENCE), eli.IMAGE_SHA)
        self.assertEqual(set(VOICES), set(eli.CAST))
        preset = json.loads((eli.ROOT / "dialogue/presets.json").read_text())
        self.assertEqual((preset["eli"]["width"], preset["eli"]["height"]), (512, 910))
        for p in preset.values():
            self.assertEqual((p["samples"], p["bounces"]), (36, 3))

    def test_every_actor_part_has_one_control(self):
        combined = set()
        for i in range(2):
            groups = eli.bindings(i)
            self.assertEqual(set(groups), set(eli.CONTROLS))
            parts = [o for group in groups.values() for o in group]
            self.assertEqual(len(parts), 45)
            self.assertEqual(len(set(parts)), 45)
            self.assertFalse(combined.intersection(parts))
            combined.update(parts)
            self.assertEqual(
                sum(name.startswith("Sculpted lock") for name in groups["Head"]), 14
            )

    def test_reject_stale_job_before_blender(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch("dialogue.render_job.sp.Popen") as popen,
        ):
            folder = Path(temp)
            scene = folder / "Dialogue.blend"
            scene.write_bytes(b"obsolete")
            for meta in [{}, {"visual_standard": eli.STYLE, "scene_sha256": "stale"}]:
                (folder / "timing.json").write_text(json.dumps(meta))
                with self.assertRaises(ValueError):
                    render(scene, folder, "cpu", 1)
            popen.assert_not_called()

    def test_mouth_control_only_affects_current_speaker(self):
        line = dict(
            speaker="Eli",
            start=1,
            end=2,
            mouth=[
                dict(start=0, end=0.6, value="A"),
                dict(start=0.6, end=1, value="X"),
            ],
        )
        self.assertEqual(mouth_scale([line], "Eli", 1.3), (0.92, 1.0, 0.24))
        self.assertEqual(mouth_scale([line], "Crowd", 1.3), (1.0, 1.0, 1.0))
        for t in (0, 1.8, 2):
            self.assertEqual(mouth_scale([line], "Eli", t), (1.0, 1.0, 1.0))
