import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from dialogue.render_tuning import tune


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.scene = SimpleNamespace(
            render=SimpleNamespace(image_settings=SimpleNamespace()),
            cycles=SimpleNamespace(),
            eevee=SimpleNamespace(),
        )

    def test_reference_is_not_changed(self):
        before = repr(self.scene)
        tune(self.scene, "reference")
        self.assertEqual(before, repr(self.scene))

    def test_fast_profile_preserves_resolution_fps_and_bounces(self):
        profiles = json.loads(
            (Path(__file__).parent / "dialogue/presets.json").read_text()
        )
        fast = profiles["fast60"]
        for key in ("width", "height", "fps", "bounces", "crf"):
            self.assertEqual(fast[key], profiles["portrait60"][key])
        tune(self.scene, fast["tuning"])
        self.assertEqual(fast["denoise"], "oidn")
        self.assertEqual(self.scene.render.engine, "CYCLES")
        self.assertEqual(self.scene.cycles.samples, fast["samples"])
        self.assertEqual(self.scene.cycles.max_bounces, fast["bounces"])
        self.assertTrue(self.scene.render.use_persistent_data)
        self.assertFalse(hasattr(self.scene.cycles, "use_camera_cull"))

    def test_eevee_uses_real_shadows(self):
        for count in (2, 4):
            tune(self.scene, f"eevee{count}")
            self.assertEqual(self.scene.render.engine, "BLENDER_EEVEE_NEXT")
            self.assertTrue(self.scene.eevee.use_shadows)
            self.assertEqual(self.scene.eevee.taa_render_samples, count)
