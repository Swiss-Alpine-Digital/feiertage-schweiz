# Feiertage Schweiz: alle 26 Kantone als JSON und CSV

Die Feiertage aller 26 Schweizer Kantone für 2026 bis 2032, maschinenlesbar und kostenlos. Für jeden Tag ist die Art angegeben:

| art | Bedeutung |
|---|---|
| `gesetzlich` | gesetzlicher Feiertag des Kantons (Art. 20a ArG und kantonales Recht) |
| `ueblich` | verbreitet arbeitsfrei, aber kein gesetzlicher Feiertag (z. B. Berchtoldstag in Zürich) |
| `halbtag` | halber Feiertag |
| `sonntag` | fällt immer auf einen Sonntag (Ostern, Pfingsten, Bettag) |

## Dateien

- `daten/feiertage-<jahr>.json`: pro Kanton Name, Hinweis zu Gemeindeabweichungen und Liste der Feiertage
- `daten/feiertage-<jahr>.csv`: `kanton;datum;name;art`, UTF-8 mit BOM (öffnet direkt in Excel)

Direkt einbinden: `https://raw.githubusercontent.com/<org>/feiertage-schweiz/main/daten/feiertage-2027.json`

Als Kalender zum Abonnieren (ICS, mit Brückentag-Hinweisen) und als Tabelle pro Kanton: https://helvecalc.ch/feiertage/

## Grenzen

- Gemeindefeiertage und Abweichungen einzelner Bezirke sind nicht enthalten. Betroffen sind vor allem AG, FR, NE und SO; der Hinweis steht im Feld `hinweis`.
- Zusätzliche freie Tage aus Arbeits- oder Gesamtarbeitsvertrag sind nicht enthalten.
- Keine Rechtsauskunft. Im Zweifel gilt das kantonale Recht.

## Quellen und Aktualisierung

Grundlage ist die Bibliothek [holidays](https://github.com/vacanza/holidays) (MIT-Lizenz), abgeglichen mit dem SECO-Anhang «Feiertage Schweiz», der Liste der kantonalen Feiertage des Bundesamts für Justiz und kantonalen Erlassen. Abweichungen zur Bibliothek sind im Exportskript mit Rechtsquelle dokumentiert. Die Daten werden jährlich und bei Gesetzesänderungen aktualisiert. Ein geplanter Lauf am 2. Januar legt Änderungen auf einen eigenen Branch und meldet sie als Issue; übernommen werden sie erst nach Prüfung per Pull Request.

Jeder Push und Pull Request durchläuft eine Datenschutzprüfung (`skripte/datenschutz.py`): Commits nur mit neutraler Adresse, keine fremden E-Mail-Adressen in Dateien. Sie läuft auch vor jedem Push: lokal über den Hook in `skripte/hooks/` (einmal pro Klon aktivieren: `git config core.hooksPath skripte/hooks`) und im jährlichen Workflow vor dem Push des Aktualisierungs-Branches.

Fehler gefunden? Bitte ein Issue eröffnen, wenn möglich mit Link auf die kantonale Rechtsquelle.

## Lizenz

Daten: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de), Namensnennung «HelveCalc (helvecalc.ch)». Skripte: MIT. Enthält Daten aus holidays © vacanza/holidays-Autorinnen und -Autoren, MIT-Lizenz (siehe `LICENSE-holidays`).
