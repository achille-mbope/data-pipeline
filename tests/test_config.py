import unittest
from pathlib import Path
from src.core.config import PipelineConfig

class TestPipelineConfig(unittest.TestCase):

    def test_default_values(self):
        cfg = PipelineConfig()
        self.assertEqual(cfg.raw_data_dir, Path("data/raw"))
        self.assertEqual(cfg.output_dir, Path("output"))
        self.assertTrue(cfg.include_visualizations)

    def test_custom_values(self):
        cfg = PipelineConfig(raw_data_dir=Path("custom/raw"), output_dir=Path("custom/output"), include_visualizations=False)
        self.assertEqual(cfg.raw_data_dir, Path("custom/raw"))
        self.assertEqual(cfg.output_dir, Path("custom/output"))
        self.assertFalse(cfg.include_visualizations)

    def test_ensure_directories_creates_them(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            cfg = PipelineConfig(raw_data_dir=base / "raw", output_dir=base / "output")
            cfg.ensure_directories()
            self.assertTrue((base / "raw").is_dir())
            self.assertTrue((base / "output").is_dir())