"""Bereinigung heterogener E-Commerce-Daten."""

import re
import pandas as pd

from src.core.decorators import timing
from src.core.logger import get_logger

logger = get_logger(__name__)

# Formate, die wir beim Datums-Parsing probieren
_DATE_FORMATS = ("%Y-%m-%d","%d.%m.%Y", "%m/%d/%Y")

class DataCleaner:
    """
    Bereinigt einen E-Commerce-Rohdatensatz.

    Jede Teilaufgabe ist eine eigene Methode (Single Responsibility),
    damit sie einzeln getestet werden kann. `clean()` orchestriert sie.
    """

    @timing
    def clean(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        df = self._drop_duplicates(df)
        df = self._normalize_names(df)
        df = self._normalize_dates(df)
        df = self._normalize_prices(df)
        df = self._flag_returns(df)
        df = self._add_time_features(df)
        df = df.reset_index(drop=True)
        return df

    def _drop_duplicates(self, df:pd.DataFrame) -> pd.DataFrame:
        before = len(df)
        df = df.drop_duplicates(subset=["OrderID"], keep="first")
        removed = before - len(df)
        if removed:
            logger.info("Duplikate entfernt: %d", removed)
        return df

    def _normalize_names(self, df:pd.DataFrame) -> pd.DataFrame:
        if "CustomerName" not in df.columns:
            return df
        names = df["CustomerName"].astype("string").str.strip()
        names = names.replace({"": pd.NA, "nan": pd.NA})
        names = names.fillna("unknown")
        df["CustomerName"] = names
        return df

    def _normalize_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        if "OrderDate" not in df.columns:
            return df
        raw = df["OrderDate"].astype(str)
        parsed = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
        for fmt in _DATE_FORMATS:
            mask = parsed.isna()
            parsed.loc[mask] = pd.to_datetime(
                raw[mask], format=fmt, errors="coerce"
            )
        invalid = parsed.isna()
        if invalid.any():
            logger.warning("Zeilen mit ungültigem Datum verworfen: %d", invalid.sum())
        df = df.loc[~invalid].copy()
        df["OrderDate"] = parsed.loc[~invalid]
        return df

    def _normalize_prices(self, df: pd.DataFrame) -> pd.DataFrame:
        if "UnitPrice" not in df.columns:
            return df
        df["UnitPrice"] = df["UnitPrice"].apply(self._parse_price)
        return df

    @staticmethod
    def _parse_price(value) -> float:
        if isinstance(value, (int, float)):
            return float(value)
        s = str(value).strip().replace("€","").strip()
        # Deutsches Format: "1.234,56" -> "1234.56"
        if "," in s and "." in s:
            s = s.replace(".","").replace(",",".")
        elif "," in s:
            s = s.replace(",",".")
        try:
            return float(s)
        except ValueError:
            return float("nan")
        

    def _flag_returns(self, df: pd.DataFrame) -> pd.DataFrame:
        if "Quantity" in df.columns:
            df["IsReturn"] = df["Quantity"] < 0
        elif "Revenue" in df.columns:
            df["IsReturn"] = df["Revenue"] < 0
        else:
            df["IsReturn"] = False
        return df

    
    def _add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        if "OrderDate" not in df.columns:
            return df
        dt = df["OrderDate"]
        df["Year"] = dt.dt.year
        df["Month"] = dt.dt.month
        df["YearMonth"] = dt.dt.to_period("M").astype(str)
        df["DayOfWeek"] = dt.dt.day_name()
        return df