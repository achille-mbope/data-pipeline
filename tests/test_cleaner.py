import unittest
import pandas as pd
from src.etl.cleaner import DataCleaner

class TestDataCleaner(unittest.TestCase):

    def setUp(self):
        self.cleaner = DataCleaner()

    # Duplikate
    def test_removes_duplicate_orders(self):
        df = pd.DataFrame({
            "OrderID": [1,1,2],
            "revenue": [10.0,10.0,20.0]
        })

        out = self.cleaner.clean(df)
        self.assertEqual(len(out),2)

    # Kundennamen
    def test_strips_whitespace_in_names(self):
        df = pd.DataFrame({
            "OrderID": [1],
            "CustomerName": [" Alice "],
            "OrderDate": ["2025-01-01"],
            "UnitPrice": [10.0],
            "Revenue": [1]
        })
        out = self.cleaner.clean(df)
        self.assertEqual(out["CustomerName"].iloc[0],"Alice")

    def test_fills_missing_name_with_unknown(self):
        df = pd.DataFrame({
            "OrderID": [1],
            "CustomerName": [None],
            "OrderDate": ["2025-01-01"],
            "UnitPrice": [10.0],
            "Revenue": [10.0],
            "Quantity": [1]
        })

        out = self.cleaner.clean(df)
        self.assertEqual(out["CustomerName"].iloc[0], "unknown")

    # OrderDate
    def test_parses_iso_date(self):
        df = pd.DataFrame({
            "OrderID": [1],
            "CustomerName": ["A"],
            "OrderDate": ["2025-01-05"],
            "UnitPrice": [10.0],
            "Revenue": [10.0],
            "Quantity": [1]
        })
        out = self.cleaner.clean(df)
        self.assertEqual(out["OrderDate"].iloc[0], pd.Timestamp("2025-01-05"))

    def test_parses_german_date(self):
        df =  pd.DataFrame({
            "OrderID": [1],
            "CustomerName": ["Julius"],
            "OrderDate": ["01.01.2025"],
            "UnitPrice": [10.0],
            "Revenue": [10.0],
            "Quantity": [1]
        })
        out = self.cleaner.clean(df)
        self.assertEqual(out["OrderDate"].iloc[0], pd.Timestamp("2025-01-01"))

    def test_drops_rows_with_unparseable_date(self):
        df = pd.DataFrame({
            "OrderID": [1,2],
            "CustomerName": ["Julius","Martin"],
            "OrderDate": ["01.01.2025", "invalid-date"],
            "UnitPrice": [10.0, 10.0],
            "Revenue": [10.0, 10.0],
            "Quantity": [1,1]
        })
        out = self.cleaner.clean(df)
        self.assertEqual(len(out),1)

    # Unit price
    def test_parses_german_currency_string(self):
        df = pd.DataFrame({
            "OrderID": [1],
            "CustomerName": ["Julis"],
            "OrderDate": ["2025-01-01"],
            "UnitPrice": ["1.234,56"],
            "Revenue": [1234.56],
            "Quantity": [1]
        })
        out = self.cleaner.clean(df)
        self.assertAlmostEqual(out["UnitPrice"].iloc[0], 1234.56)

    # Quantity / Retouren
    def test_flags_returns(self):
        df = pd.DataFrame({
            "OrderID": [1,2],
            "CustomerName": ["Julius", "Thomas"],
            "OrderDate": ["05.01.2025", "2025-01-06"],
            "UnitPrice": [10.0, -10.0],
            "Quantity": [1, -1]
        })
        out = self.cleaner.clean(df)
        self.assertIn("IsReturn", out.columns)
        self.assertTrue(out.loc[out["OrderID"] == 2, "IsReturn"].iloc[0])
        self.assertFalse(out.loc[out["OrderID"] == 1, "IsReturn"].iloc[0])
        self.assertEqual(out["OrderDate"].iloc[0], pd.Timestamp("2025-01-05"))

    # Zeitliche Ableitungen
    def test_adds_time_columns(self):
        df = pd.DataFrame({
            "OrderID": [1],
            "CustomerName": ["Thomas"],
            "OrderDate": ["2025-01-01"],
            "UnitPrice": [10.0],
            "Revenue": [10.0],
            "Quantity": [1]
        })
        out = self.cleaner.clean(df)
        for col in ("Year", "Month", "YearMonth", "DayOfWeek"):
            self.assertIn(col, out.columns)

    # Idempotenz
    def test_clean_is_idempotent(self):
        df = pd.DataFrame({
            "OrderID": [1],
            "CustomerName": ["  John "],
            "OrderDate": ["01.06.2026"],
            "UnitPrice": ["1.234,56 €"],
            "Revenue": [1234.56],
            "Quantity": [1]
        })
        once = self.cleaner.clean(df)
        twice = self.cleaner.clean(once)
        pd.testing.assert_frame_equal(once, twice)