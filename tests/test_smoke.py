import unittest
from pathlib import Path

from src.core.config import PipelineConfig
from src.etl.cleaner import DataCleaner
from src.etl.extractor import DataExtractor

class TestSmoke(unittest.TestCase):

    def test_extract_then_clean(self):
        cfg = PipelineConfig()
        path = Path("data/raw/sample_data.csv")
        if not path.exists():
            self.skipTest(f"{path} nicht vorhanden — erst Generator ausführen")

        raw = DataExtractor().extract(path)
        self.assertGreater(len(raw), 0)

        clean = DataCleaner().clean(raw)
        self.assertGreater(len(clean), 0)
        self.assertLessEqual(len(clean), len(raw))
        self.assertIn("OrderDate", clean.columns)
        self.assertTrue(
            clean["OrderDate"].dtype.kind == "M",
            "OrderDate muss datetime sein"
        )
        self.assertIn("IsReturn", clean.columns)