# Changelog

Änderungen werden aus der Git-Commit-Historie zusammengefasst. Da bisher keine
Versionen oder Release-Tags vorhanden sind, sind die Einträge nach Commit-Datum
gruppiert.

## 2026-12-07

- **Behoben:** `NoNegativeRevenueRule` behandelt fehlende `IsReturn`-Werte
  (`NaN`) als Nicht-Retouren. (`ac4bd52`)
- **Hinzugefügt:** `DataValidator` mit austauschbaren Validierungsregeln sowie
  Validator-Tests. (`b0194dd`)

## 2026-12-06

- **Hinzugefügt:** `DataCleaner` zur Bereinigung von Duplikaten, Namen, Datums-
  und Preiswerten sowie zur Kennzeichnung von Retouren und Erzeugung von
  Zeitmerkmalen. (`41f9e78`)
- **Hinzugefügt:** End-to-End-Smoke-Test als Skript und Unittest. (`7d62d89`)

## 2026-12-04

- **Hinzugefügt:** `DataExtractor` zum Einlesen von CSV- und JSON-Dateien sowie
  zugehörige Tests. (`ef612b0`)

## 2026-12-02

- **Hinzugefügt:** Seedbarer Generator für synthetische E-Commerce-Daten mit
  absichtlich eingebauten Datenfehlern. (`b7d6338`)

## 2026-12-01

- **Hinzugefügt:** Grundstruktur des Projekts, Abhängigkeiten und Verzeichnisse
  für Roh- und verarbeitete Daten. (`409bab8`)
- **Hinzugefügt:** Timing-Decorator mit Metrikerfassung und Tests. (`5c6861c`)
- **Hinzugefügt:** `PipelineConfig` und Logger mit Tests. (`fbae27a`)
- **Hinzugefügt:** `PipelineStep`-Abstraktion und Pipeline-Orchestrator mit
  Tests. (`062e200`)
