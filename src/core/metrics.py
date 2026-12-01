"""Metriken-Samlung für Pipeline-Schritte."""
from dataclasses import dataclass, field

@dataclass(frozen=True)
class TimingRecord:
    """Repräsentiert eine einzelne Metrik-Aufzeichnung für einen Schritt."""
    name: str
    duration: float

@dataclass
class StepMetrics:
    """Sammelt Laufzeit-Messungen aus dem `timing`-Decorator."""
    records: list[TimingRecord] = field(default_factory=list)

    def add(self, name: str, duration: float):
        """Fügt eine neue Metrik-Aufzeichnung hinzu."""
        self.records.append(TimingRecord(name=name, duration=duration)) 

    def total_duration(self) -> float:
        """Gibt die Gesamtzeit aller aufgezeichneten Schritte zurück."""
        return sum(record.duration for record in self.records)

    def summary(self) -> dict[str, float]:
        """Gibt eine Zusammenfassung der Metriken zurück."""
        return {record.name: record.duration for record in self.records}