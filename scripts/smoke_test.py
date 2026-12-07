"""End-to-End-Smoke-Test: Extract -> clean."""
from pathlib import Path

from src.core.config import PipelineConfig
from src.etl.cleaner import DataCleaner
from src.etl.extractor import DataExtractor
from src.etl.validator import build_default_validator

def main() -> None:
    cfg = PipelineConfig()
    cfg.ensure_directories()

    raw_path = Path("data/raw/sample_data.csv")
    if not raw_path.exists():
        raise SystemExit(
            f"Datei fehlt: {raw_path}\n"
            "Bitte zuerst generieren:\n"
            "  python -m scripts.generate_sample_data --rows 5000 --seed 42"
        )

    raw = DataExtractor().extract(raw_path)
    print(f"Raw: {len(raw)} Zeilen")

    clean = DataCleaner().clean(raw)
    print(f"Clean: {len(clean)} Zeilen")
    print(f"Returns: {int(clean['IsReturn'].sum())}")

    report = build_default_validator().validate(clean)
    print(f"Valid:  {report.is_valid()} (Failures: {report.total_failures()})")
    for r in report.results:
        mark = "✅" if r.passed else "❌"
        print(f"  {mark} {r.rule}: {r.message}")

if __name__ == "__main__":
    main()