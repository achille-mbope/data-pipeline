"""Zentrale Konfiguration der Pipeline"""
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class PipelineConfig:
    """Konfigurationsobjekt für alle Pipeline-Stufen."""
    raw_data_dir: Path = field(default_factory=lambda: Path("data/raw"))
    processed_data_dir: Path = field(default_factory=lambda: Path("data/processed"))
    output_dir: Path = field(default_factory=lambda: Path("output"))
    log_dir: Path = field(default_factory=lambda: Path("logs"))
    include_visualizations: bool = True

    def ensure_directories(self):
        """Stellt sicher, dass die Verzeichnisse existieren."""
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)