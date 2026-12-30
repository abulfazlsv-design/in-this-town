from pathlib import Path
import tempfile
import json
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from dialogue.render_job import from_benchmark, select_renderer, environment
from dialogue.render_tuning import configure


class RenderJob(unittest.TestCase):
    def test_choice_survives_separate_stages(self):
        for renderer in ("cpu", "optix", "cuda", "eevee"):
            self.assertEqual(select_renderer({"renderer": renderer}, None), renderer)
        with self.assertRaises(ValueError):
            select_renderer({"renderer": "eevee"}, "optix")
        with self.assertRaises(ValueError):
            select_renderer({"renderer": "unknown"}, None)

    def test_only_a_complete_fast_gpu_benchmark_is_eligible(self):
        report = dict(
            renderer="optix",
            device="NVIDIA",
            frames=150,
            fps=30,
            size=[512, 910],
            total_s=21.5,
            pipeline="Eli-Soft-v4",
        )
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "report.json"
            path.write_text(json.dumps(report))
            self.assertEqual(from_benchmark(path), "optix")
            for key, value in [
                ("renderer", "cpu"),
                ("frames", 2),
                ("device", ""),
                ("fps", 60),
                ("total_s", 22.5),
                ("pipeline", "preview-v2"),
            ]:
                path.write_text(json.dumps(dict(report, **{key: value})))
                with self.assertRaises(ValueError):
                    from_benchmark(path)

    def test_no_eevee_fallback(self):
        with patch("pathlib.Path.is_file", return_value=False):
            with self.assertRaisesRegex(RuntimeError, "NVIDIA EGL"):
                environment("eevee")

    def test_cpu_uses_cycles(self):
        scene = SimpleNamespace(render=SimpleNamespace(), cycles=SimpleNamespace())
        self.assertEqual(configure(scene, "cpu", None), "CPU")
        self.assertEqual((scene.render.engine, scene.cycles.device), ("CYCLES", "CPU"))
