"""Exportiert die Feiertage aller 26 Kantone als JSON und CSV je Jahr.
Aufruf: python skripte/export.py 2026 2032
Benötigt: holidays==0.110 (MIT-Lizenz)."""
import datetime, json, pathlib, sys
import holidays
from dateutil.easter import easter
from holidays.constants import DE_FACTO, HALF_DAY, OPTIONAL, PUBLIC

ROOT = pathlib.Path(__file__).resolve().parents[1]
CANTONS = {"AG": "Aargau", "AI": "Appenzell Innerrhoden", "AR": "Appenzell Ausserrhoden", "BE": "Bern", "BL": "Basel-Landschaft",
           "BS": "Basel-Stadt", "FR": "Freiburg", "GE": "Genf", "GL": "Glarus", "GR": "Graubünden", "JU": "Jura", "LU": "Luzern",
           "NE": "Neuenburg", "NW": "Nidwalden", "OW": "Obwalden", "SG": "St. Gallen", "SH": "Schaffhausen", "SO": "Solothurn",
           "SZ": "Schwyz", "TG": "Thurgau", "TI": "Tessin", "UR": "Uri", "VD": "Waadt", "VS": "Wallis", "ZG": "Zug", "ZH": "Zürich"}
# SECO-Anhang «Feiertage Schweiz»: Kantone mit Abweichungen je Bezirk/Gemeinde.
COMMUNAL_VARIATION = {
    "AG": "Gezählt ist die Regel der Bezirke Aarau, Brugg, Kulm, Lenzburg und Zofingen. In den Bezirken Baden, Bremgarten, Laufenburg, Muri, Rheinfelden und Zurzach gelten statt Berchtoldstag, Ostermontag, Pfingstmontag und Stephanstag Fronleichnam, Mariä Himmelfahrt, Allerheiligen und Mariä Empfängnis (SECO-Anhang Feiertage, Stand 12.12.2024).",
    "FR": "Katholische und reformierte Gemeinden haben unterschiedliche Feiertage.",
    "NE": "Abweichende Regeln in der Gemeinde Le Landeron (zusätzlich Fronleichnam).",
    "SO": "Im Bezirk Bucheggberg sind Fronleichnam, Mariä Himmelfahrt und Allerheiligen keine Feiertage.",
}
# Ergänzungen aus amtlichen kantonalen Quellen, die die Bibliothek nicht führt (Kategorie "o" = üblich, nicht gesetzlich).
# ZH: Berchtoldstag ist laut zh.ch kein gesetzlicher Feiertag, aber verbreitet arbeitsfrei.
ERGAENZUNG = {"ZH": [("01-02", "Berchtoldstag", "o")]}
# Korrekturen gegenüber der Bibliothek, belegt mit kantonalem Recht.
# NE: Fronleichnam nur in Le Landeron, nicht kantonal (Loi sur le dimanche et les jours fériés, RSN 941.02, Art. 3;
# SECO-Anhang «Feiertage Schweiz»). Geprüft 07.12.2026.
ENTFERNEN = {"NE": {"Fronleichnam"}, "AG": {"Tag der Arbeit"}}
# Kategorie-Korrekturen nach SECO-Anhang «Feiertage Schweiz» (Tabelle Stand 12.12.2024, Abgleich 23.12.2026), je Kanton
# Name -> Kategorie. AG: der 1. Mai gilt in keinem Bezirk (ag.ch); Hauptregel Bezirke Aarau, Brugg, Kulm, Lenzburg,
# Zofingen, katholische Bezirkstage als «o». SO: Hauptregel ohne Bucheggberg. GR: Karfreitag ist Feiertag
# (Gesetz über die öffentlichen Ruhetage GR, Art. 2 Abs. 1 lit. b).
KATEGORIE = {"AG": {"Fronleichnam": "o", "Mariä Himmelfahrt": "o", "Allerheiligen": "o", "Mariä Empfängnis": "o"},
             "SO": {"Fronleichnam": "p", "Mariä Himmelfahrt": "p", "Allerheiligen": "p"},
             "GR": {"Karfreitag": "p"}}
# SO: Tage der Hauptregel, die die Bibliothek für SO nicht führt. Zahl = Tage nach Ostersonntag, Tupel = (Monat, Tag).
ZUSATZ = {"SO": [("Fronleichnam", 60), ("Mariä Himmelfahrt", (8, 15)), ("Allerheiligen", (11, 1))]}
CAT = {PUBLIC: "p", OPTIONAL: "o", HALF_DAY: "h", DE_FACTO: "d"}

def jahr(kanton, y):
    cal = holidays.country_holidays("CH", subdiv=kanton, years=y, language="de", categories=tuple(CAT))
    cats = {}
    for c, code in CAT.items():
        for d in holidays.country_holidays("CH", subdiv=kanton, years=y, categories=(c,)):
            cats[d] = cats.get(d, "") + code
    rows = [[d.isoformat()[5:], cal.get(d), KATEGORIE.get(kanton, {}).get(cal.get(d), cats.get(d, "p"))] for d in sorted(cal) if cal.get(d) not in ENTFERNEN.get(kanton, set())]
    ostern = easter(y)
    for name, tag in ZUSATZ.get(kanton, []):
        d = ostern + datetime.timedelta(days=tag) if isinstance(tag, int) else datetime.date(y, *tag)
        if d.isoformat()[5:] not in {r[0] for r in rows}: rows.append([d.isoformat()[5:], name, "p"])
    have = {r[0] for r in rows}
    rows += [list(e) for e in ERGAENZUNG.get(kanton, []) if e[0] not in have]
    return sorted(rows)

ART = {"p": "gesetzlich", "o": "ueblich", "h": "halbtag", "d": "sonntag"}

if __name__ == "__main__":
    # Schreibt daten/feiertage-<jahr>.json und .csv (UTF-8 mit BOM, Semikolon, CRLF für Excel).
    von, bis = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (2026, 2032)
    stand = datetime.date.today().isoformat()
    ziel = ROOT / "daten"
    ziel.mkdir(exist_ok=True)
    for y in range(von, bis + 1):
        kantone, csv = {}, ["kanton;datum;name;art"]
        for k in sorted(CANTONS):
            liste = [{"datum": f"{y}-{md}", "name": n, "art": "+".join(ART[c] for c in cat)} for md, n, cat in jahr(k, y)]
            kantone[k] = {"name": CANTONS[k], "hinweis": COMMUNAL_VARIATION.get(k), "feiertage": liste}
            csv += [f"{k};{f['datum']};{f['name']};{f['art']}" for f in liste]
        (ziel / f"feiertage-{y}.json").write_text(json.dumps({"jahr": y, "stand": stand, "quelle": f"holidays {holidays.__version__}", "kantone": kantone}, ensure_ascii=False, indent=1), encoding="utf-8")
        (ziel / f"feiertage-{y}.csv").write_bytes(("\ufeff" + "\r\n".join(csv) + "\r\n").encode("utf-8"))
    print(f"{ziel}: {von}-{bis}, {len(CANTONS)} Kantone")
