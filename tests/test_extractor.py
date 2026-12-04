import json
import tempfile
import unittest
from pathlib import Path
import pandas as pd
from src.etl.extractor import DataExtractor

class TestDataExtractor(unittest.TestCase):

    def setUp(self):
        # Create a temporary directory for test files
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

        # Create a sample CSV file
        self.csv_file = self.dir / "test_data.csv"
        df = pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['Alice', 'Bob', 'Charlie'],
            'age': [25, 30, 35]
        })
        df.to_csv(self.csv_file, index=False)

        # Create a sample JSON file
        self.json_file = self.dir / "test_data.json"
        data = [
            {'id': 1, 'name': 'Alice', 'age': 25},
            {'id': 2, 'name': 'Bob', 'age': 30},
            {'id': 3, 'name': 'Charlie', 'age': 35}
        ]
        with open(self.json_file, 'w') as f:
            json.dump(data, f)

    def tearDown(self):
        # Clean up the temporary directory
        self.tmp.cleanup()

    def test_extract_csv(self):
        p = self.dir / "test_data.csv"
        pd.DataFrame({"a": [1,2], "b": ["x","y"]}).to_csv(p, index=False)  # Create CSV file for testing
        df = DataExtractor().extract(p)
        self.assertEqual(len(df), 2)
        self.assertListEqual(list(df.columns), ["a", "b"])

    def test_extract_json(self):
        p = self.dir / "test_data.json"
        data = [{"a": 1, "b": "x"}, {"a": 2, "b": "y"}]
        with open(p, 'w') as f:
            json.dump(data, f)  # Create JSON file for testing
        df = DataExtractor().extract(p)
        self.assertEqual(len(df), 2)
        self.assertListEqual(list(df.columns), ["a", "b"])


    def test_raises_on_missing_file(self):
        p = self.dir / "non_existent_file.csv"
        with self.assertRaises(FileNotFoundError):
            DataExtractor().extract(p)

    def test_raises_on_unsupported_file_type(self):
        p = self.dir / "unsupported_file.txt"
        p.write_text("This is a test.")  # Create a text file for testing
        with self.assertRaises(ValueError):
            DataExtractor().extract(p)

    def test_extract_many_combines_files(self):
        p1 = self.dir / "a.csv"
        p2 = self.dir / "b.csv"
        pd.DataFrame({"a": [1]}).to_csv(p1, index=False)
        pd.DataFrame({"a": [2]}).to_csv(p2, index=False)
        df = DataExtractor().extract_many([p1, p2])
        self.assertEqual(len(df), 2)

    def test_extract_many_empty_returns_empty_dataframe(self):
        df = DataExtractor().extract_many([])
        self.assertTrue(df.empty)