# Data Analysis & Reporting Pipeline

Modulare, objektorientierte ETL-Pipeline für E-Commerce-Transaktionsdaten. Das
Projekt befindet sich in Entwicklung.

## Aktueller Funktionsumfang

- Einlesen von CSV- und JSON-Dateien
- Bereinigen von Duplikaten, Namen, Datums- und Preiswerten sowie Kennzeichnen
  von Retouren und Erzeugen von Zeitmerkmalen
- Regelbasierte Datenvalidierung, unter anderem für Pflichtspalten, negative
  Umsätze, zukünftige Bestelldaten, Regionen und Mindestzeilenzahlen
- Pipeline-Grundbausteine mit Konfiguration, Logging und Laufzeitmetriken
- Generator für reproduzierbare, absichtlich fehlerbehaftete Beispieldaten
- Smoke-Test für den Ablauf Extraktion → Bereinigung → Validierung

KPI- und Trendanalysen, Visualisierungen sowie Excel- und JSON-Reports gehören
zum Projektziel, sind aber noch nicht implementiert.

## Technologien

- Python 3.14
- Pandas
- PyUnit (`unittest`)
- openpyxl
- matplotlib

## Einrichtung (Windows / PowerShell)

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Tests

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

## Beispieldaten und Smoke-Test

Beispieldaten generieren:

```powershell
python -m scripts.generate_sample_data --rows 5000 --seed 42
```

ETL-Smoke-Test ausführen:

```powershell
python -m scripts.smoke_test
```

Der Generator schreibt standardmäßig nach `data/raw/sample_data.csv`. Der
Smoke-Test liest diese Datei ein, bereinigt und validiert die Daten.

## Änderungsverlauf

Siehe [CHANGELOG.md](CHANGELOG.md) für die aus den Git-Commits abgeleiteten
Änderungen.
