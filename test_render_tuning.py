import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from dialogue.render_tuning import select_gpu, tune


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

    def test_missing_gpu_stops_before_render(self):
        self.scene.render.engine = "CYCLES"
        prefs = SimpleNamespace(get_devices_for_type=lambda backend: [])
        with self.assertRaisesRegex(RuntimeError, "Ingen CUDA"):
            select_gpu(self.scene, prefs, "CUDA")
        self.assertFalse(hasattr(self.scene.cycles, "device"))

    def test_single_gpu_keeps_reference_sampling(self):
        self.scene.render.engine = "CYCLES"
        self.scene.cycles.samples = 5
        devices = [
            SimpleNamespace(id=i, type=t, name="Test", use=True)
            for i, t in enumerate(["CPU", "OPTIX", "OPTIX"])
        ]
        prefs = SimpleNamespace(get_devices_for_type=lambda backend: devices)
        select_gpu(self.scene, prefs, "OPTIX")
        self.assertEqual([d.use for d in devices], [False, True, False])
        self.assertEqual(self.scene.cycles.device, "GPU")
        self.assertEqual(self.scene.cycles.samples, 5)
