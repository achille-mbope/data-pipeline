from pathlib import Path
from typing import Iterable
import pandas as pd
from src.core.decorators import timing
from src.core.logger import get_logger

logger = get_logger(__name__)

_SUPPORTED_FILE_TYPES = {".csv":"csv",".json":"json"}

class DataExtractor:
    def __init__(self):
        pass

    """
    Liest Rohdaten aus einer CSV- oder JSON-Datei und gibt sie als Pandas DataFrame zurück.
    """
    @timing
    def extract(self, file_path: Path) -> pd.DataFrame:
        if not file_path.exists():
            raise FileNotFoundError(f"Datei nicht gefunden: {file_path}")

        ext = file_path.suffix.lower()
        if ext not in _SUPPORTED_FILE_TYPES:
            raise ValueError(f"Nicht unterstütztes Format: {ext}")

        logger.info("Lese Datei: %s...", file_path)

        if ext == ".csv":
            return pd.read_csv(file_path)

        return pd.read_json(file_path)


    @timing
    def extract_many(self, file_paths: Iterable[Path]) -> pd.DataFrame:
        paths = list(file_paths)
        if not paths:
            logger.warning("Keine Dateien zum Extrahieren angegeben.")
            return pd.DataFrame()
        
        dataframes = []
        for path in file_paths:
            try:
                df = self.extract(path)
                dataframes.append(df)
            except Exception as e:
                logger.warning(f"Error occurred while extracting {path}: {e}")
        
        return pd.concat(dataframes, ignore_index=True)

       
        