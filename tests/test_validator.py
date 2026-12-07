import unittest
from datetime import date

import pandas as pd

from src.etl.validator import (
    DataValidator, 
    ValidationReport, 
    RequiredColumnsRule,
    NoNegativeRevenueRule,
    NoFutureOrdersRule,
    ValidRegionRule,
    MinRowCountRule,
    RuleResult,
 )

def _sample_df(**overrides) -> pd.DataFrame:
    """Basis-DataFrame für Tests, gezielt veränderbar."""
    base = {
        "OrderID": [1, 2, 3],
        "OrderDate": pd.to_datetime(["2026-02-25","2026-05-01","2026-07-07"]),
        "CustomerName": ["Anna Schimdt", "John Weidel", "Jean Laurier"],
        "Region": ["Nord", "West", "Nord"],
        "Category": ["Elektronik", "Möbel", "Bürobedarf"],
        "Quantity": [1, 2, 3],
        "UnitPrice": [10.0,20.0,30.0],
        "Revenue": [10.0, 40.0, 90.0],
        "IsReturn": [False, False, False]
    }
    base.update(overrides)
    return pd.DataFrame(base)

# ValidationReport
class TestValidationReport(unittest.TestCase):

    def test_empty_report_is_valid(self):
        report = ValidationReport()
        self.assertTrue(report.is_valid())
        self.assertEqual(report.total_failures(),0)

    def test_report_with_results(self):
        report = ValidationReport()
        report.add(RuleResult("r1", passed=True, failed_rows=0, message="ok"))
        report.add(RuleResult("r2", passed=False, failed_rows=3, message="3 bad rows"))

        self.assertFalse(report.is_valid())
        self.assertEqual(report.total_failures(), 3)

    def test_report_to_dict(self):
        report = ValidationReport()
        report.add(RuleResult("r1", passed=True, failed_rows=0, message="ok"))
        d = report.to_dict()
        self.assertIn("is_valid", d)
        self.assertIn("total_failures", d)
        self.assertEqual(len(d["results"]), 1)
        self.assertEqual(d["results"][0]["rule"], "r1")

class TestRequiredColumnsRule(unittest.TestCase):

    def test_passes_when_all_present(self):
        rule = RequiredColumnsRule(["OrderID", "Revenue"])
        result = rule.validate(_sample_df())
        self.assertTrue(result.passed)

    def test_fails_when_column_missing(self):
        rule = RequiredColumnsRule(["OrderID", "Missing"])
        df = _sample_df().drop(columns=["Revenue"])
        result = rule.validate(df)
        self.assertFalse(result.passed)
        self.assertIn("Missing", result.message)

class TestNoNegativeRevenueRule(unittest.TestCase):

    def test_passes_without_negatives(self):
        result = NoNegativeRevenueRule().validate(_sample_df())
        self.assertTrue(result.passed)

    def test_fails_with_negative_revenue_on_non_return(self):
        df = _sample_df(Revenue=[10.0, -5.0, 30.0])
        # IsReturn standardmäßig False -> -5.0 ist ein Fehler
        result = NoNegativeRevenueRule().validate(df)
        self.assertFalse(result.passed)
        self.assertEqual(result.failed_rows, 1)

    def test_allows_negative_revenue_on_return(self):
        df = _sample_df(Revenue=[10.0, -5.0, 30.0], IsReturn=[False, True, False])
        result = NoNegativeRevenueRule().validate(df)
        self.assertTrue(result.passed)

    def test_nan_return_is_treated_as_not_return(self):
        """Zeile mit negativem Umsatz und NaN-IsReturn muss als Fehler zählen."""
        import math
        df = _sample_df(
            Revenue=[10.0, -5.0, 30.0],
            IsReturn=[False, math.nan, False]
        )
        result = NoNegativeRevenueRule().validate(df)
        self.assertEqual(result.failed_rows, 1)

class TestNoFutureOrdersRule(unittest.TestCase):

    def test_passes_with_past_dates(self):
        result = NoFutureOrdersRule(reference_date=date(2026, 8, 1)).validate(_sample_df())
        self.assertTrue(result.passed)

    def test_fails_with_future_date(self):
        df = _sample_df()
        df.loc[0, "OrderDate"] = pd.Timestamp("2099-01-01")
        result = NoFutureOrdersRule(reference_date=date(2026, 8, 1)).validate(df)
        self.assertFalse(result.passed)
        self.assertEqual(result.failed_rows, 1)

    def test_allows_date_on_reference_date(self):
        df = _sample_df(OrderDate=[pd.Timestamp("2026-08-01")] * 3)
        result = NoFutureOrdersRule(reference_date=date(2026, 8, 1)).validate(df)
        self.assertTrue(result.passed)
        self.assertEqual(result.failed_rows, 0)

    def test_skips_when_date_column_is_missing(self):
        df = _sample_df().drop(columns=["OrderDate"])
        result = NoFutureOrdersRule(reference_date=date(2026, 8, 1)).validate(df)
        self.assertTrue(result.passed)
        self.assertIn("übersprungen", result.message)

    def test_uses_today_by_default(self):
        df = _sample_df()
        df.loc[0, "OrderDate"] = pd.Timestamp.today() + pd.Timedelta(days=365)
        result = NoFutureOrdersRule().validate(df)
        self.assertFalse(result.passed)

class TestValidRegionRule(unittest.TestCase):

    def test_passes_with_known_region(self):
        result = ValidRegionRule(["Nord", "Süd", "West", "Ost"]).validate(_sample_df())
        self.assertTrue(result.passed)

    def test_fails_with_unknown_region(self):
        df = _sample_df(Region=["Nord", "Mars", "West"])
        result = ValidRegionRule(["Nord", "Süd", "West", "Ost"]).validate(df)
        self.assertFalse(result.passed)
        self.assertEqual(result.failed_rows, 1)
        self.assertIn("Mars", result.message)

class TestMinRowCountRule(unittest.TestCase):
    def test_passes_with_enough_rows(self):
        result = MinRowCountRule(min_rows=2).validate(_sample_df())
        self.assertTrue(result.passed)

    def test_fails_with_too_few_rows(self):
        result = MinRowCountRule(min_rows=10).validate(_sample_df())
        self.assertFalse(result.passed)
        self.assertEqual(result.failed_rows, 3)

class TestDataValidator(unittest.TestCase):

    def test_empty_rules_gives_valid_report(self):
        report = DataValidator(rules=[]).validate(_sample_df())
        self.assertTrue(report.is_valid())

    def test_runs_all_rules(self):
        rules = [
            RequiredColumnsRule(["OrderID"]),
            NoNegativeRevenueRule(),
            MinRowCountRule(min_rows=1)
        ]
        report = DataValidator(rules=rules).validate(_sample_df())
        self.assertTrue(report.is_valid())
        self.assertEqual(len(report.results), 3)

    def test_strict_mode_raises_on_failure(self):
        from src.etl.validator import ValidationError
        rules = [MinRowCountRule(min_rows=100)]
        validator = DataValidator(rules=rules, strict=True)
        with self.assertRaises(ValidationError):
            validator.validate(_sample_df())

    def test_non_strict_mode_does_not_raise(self):
        rules = [MinRowCountRule(min_rows=100)]
        validator = DataValidator(rules=rules, strict=False)
        report = validator.validate(_sample_df())
        self.assertFalse(report.is_valid())

    def test_rule_that_crashes_is_captured(self):
        class ExplodingRule:
            name = "ExplodingRule"

            def validate(self, df):
                raise RuntimeError("boom")

        report = DataValidator(rules=[ExplodingRule()]).validate(_sample_df())
        self.assertFalse(report.is_valid())
        self.assertEqual(len(report.results), 1)
        self.assertEqual(report.results[0].rule, "ExplodingRule")
        self.assertEqual(report.results[0].failed_rows, len(_sample_df()))
        self.assertIn("boom", report.results[0].message)

class TestDefaultValidator(unittest.TestCase):
    def test_default_validator_passes_on_clean_sample(self):
        from src.etl.validator import build_default_validator
        report = build_default_validator().validate(_sample_df())
        self.assertTrue(report.is_valid(), report.to_dict())