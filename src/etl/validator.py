"""Validierung bereigniter E-Commerce-Daten."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Iterable, Sequence

import pandas as pd

from src.core.decorators import timing
from src.core.logger import get_logger

DEFAULT_REGIONS = ("Nord", "Süd", "West", "Ost")

REQUIRED_COLUMNS = (
    "OrderID", "OrderDate", "CustomerName", "Region",
    "Category", "Quantity", "UnitPrice", "Revenue"
)

logger = get_logger(__name__)

def build_default_validator(strict: bool = False) -> DataValidator:
    """Erzeugt einen Validator mit dem Standard-Regelsatz."""
    return DataValidator(
        rules=[
            RequiredColumnsRule(REQUIRED_COLUMNS),
            NoNegativeRevenueRule(),
            NoFutureOrdersRule(),
            ValidRegionRule(DEFAULT_REGIONS),
            MinRowCountRule(min_rows=1)
        ],
        strict=strict
    )

@dataclass(frozen=True)
class RuleResult:
    """Ergebnis einer einzelnen Regel."""
    rule: str
    passed: bool
    failed_rows: int
    message: str

@dataclass
class ValidationReport:
    """Gesamtergebnis der Validierung."""
    results: list[RuleResult] = field(default_factory=list)

    def add(self, result: RuleResult) -> None:
        self.results.append(result)

    def is_valid(self) -> bool:
        return all(r.passed for r in self.results)

    def total_failures(self) -> int:
        return sum(r.failed_rows for r in self.results)

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_valid": self.is_valid(),
            "total_failures": self.total_failures(),
            "results": [
                {
                    "rule": r.rule,
                    "passed": r.passed,
                    "failed_rows": r.failed_rows,
                    "message": r.message
                }
                for r in self.results
            ]
        }

class ValidationError(Exception):
    """Wird im strict-Modus geworfen, wenn Validierung fehlschlägt."""

class ValidationRule(ABC):
    """
    Interface für Validierungsregeln.

    Jede Regel kennt ihren Namen und kann einen DataFrame prüfen.
    Neue Regeln = new Klassen (Open/Closed - Prinzip)
    """
    name: str = "ValidationRule"

    @abstractmethod
    def validate(self, data: pd.DataFrame) -> RuleResult:
        ...


class RequiredColumnsRule(ValidationRule):
    name = "RequiredColumnsRule"

    def __init__(self, required: Sequence[str]):
        self.required = list(required)

    def validate(self, data: pd.DataFrame) -> RuleResult:
        missing = [c for c in self.required if c not in data.columns]
        if missing:
            return RuleResult(
                rule=self.name,
                passed=False,
                failed_rows=len(data),
                message=f"Fehlende Spalten: {', '.join(missing)}"
            )
        return RuleResult(self.name, True, 0, "Alle Spalten vorhanden")

class NoNegativeRevenueRule(ValidationRule):
    name = "NoNegativeRevenueRule"

    def __init__(self, revenue_col: str = "Revenue", return_col: str = "IsReturn"):
        self.revenue_col = revenue_col
        self.return_col = return_col

    def validate(self, data: pd.DataFrame) -> RuleResult:
        if self.revenue_col not in data.columns:
            return RuleResult(self.name, True, 0, "Spalte fehlt - übersprungen")

        mask = data[self.revenue_col] < 0
        if self.return_col in data.columns:
            mask &= ~data[self.return_col].fillna(False).astype(bool)

        failed =  int(mask.sum())
        if failed:
            return RuleResult(
                self.name,
                False,
                failed,
                f"{failed} Zeilen mit negativem Umsatz (kein Return)"
            )
        return RuleResult(self.name, True, 0, "Kein ungültiger negativer Umsatz")

class NoFutureOrdersRule(ValidationRule):
    name = "NoFutureOrdersRule"

    def __init__(self, date_col: str = "OrderDate", reference_date: date | None = None):
        self.date_col = date_col
        self.reference_date = reference_date

    def validate(self, data: pd.DataFrame) -> RuleResult:
        if self.date_col not in data.columns:
            return RuleResult(self.name, True, 0, "Spalte fehlt - übersprungen")

        ref = pd.Timestamp(self.reference_date or date.today())
        dates = pd.to_datetime(data[self.date_col], errors="coerce")
        failed = int((dates > ref).sum())
        if failed:
            return RuleResult(
                self.name,
                False,
                failed,
                f"{failed} Zeilen mit Datum nach {ref.date()}"
            )
        return RuleResult(
            self.name,
            True,
            0,
            f"Keine Daten nach {ref.date()}"
        )

class ValidRegionRule(ValidationRule):
    name = "ValidRegionRule"

    def __init__(self, allowed: Iterable[str], region_col: str = "Region"):
        self.allowed = set(allowed)
        self.region_col = region_col

    def validate(self, data: pd.DataFrame) -> RuleResult:
        if self.region_col not in data.columns:
            return RuleResult(self.name, True, 0, "Spalte fehlt -übersprungen")

        unknow = ~data[self.region_col].isin(self.allowed)
        failed = int(unknow.sum())
        if failed:
            values = sorted(data.loc[unknow, self.region_col].unique().tolist()) 
            return RuleResult(
                self.name,
                False,
                failed,
                f"{failed} Zeilen mit unbekannter Region: {values}"
            )
        return RuleResult(self.name, True, 0, "Alle Regionen gültig")

class MinRowCountRule(ValidationRule):
    name = "MinRowCountRule"

    def __init__(self, min_rows: int):
        self.min_rows = min_rows

    def validate(self, data: pd.DataFrame) -> RuleResult:
        n = len(data)
        if n < self.min_rows:
            return RuleResult(
                self.name,
                False,
                n,
                f"Nur {n} Zeilen - mindesten {self.min_rows} erwartet"
            )
        return RuleResult(self.name, True, 0, f"{n} Zeilen (min. {self.min_rows})")

class DataValidator:
    """
    Führt konfogurierte Regeln aus und erzeugt einen ValidationReport.

    Neue Regeln injizieren, kein Code.Change nötig (open/closed).
    Kennt nur das ValidationRule-Interface (Dependency Inversion)
    """

    def __init__(self, rules: Iterable[ValidationRule], strict: bool = False):
        self._rules = list(rules)
        self._strict = strict

    @property
    def rules(self) -> list[ValidationRule]:
        return list(self._rules)

    def validate(self, data: pd.DataFrame) -> ValidationReport:
        report = ValidationReport()
        for rule in self._rules:
            result = self._safe_run(rule, data)
            report.add(result)
            log = logger.info if result.passed else logger.warning
            log("Regel %s: %s", result.rule, result.message)
        if self._strict and not report.is_valid():
            raise ValidationError(
                f"Validierung fehlgeschlagen: {report.total_failures()} Problem(e)"
            )
        return report

    @staticmethod
    def _safe_run(rule: ValidationRule, data: pd.DataFrame) -> RuleResult:
        try:
            return rule.validate(data)
        except Exception as exc:
            logger.exception("Regel %s ist abgestürzt", getattr(rule, "name","?"))
            return RuleResult(
                rule=getattr(rule, "name", type(rule).__name__),
                passed=False,
                failed_rows=len(data),
                message=f"Regel-Crash: {exc}"
            )