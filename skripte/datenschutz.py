"""Datenschutzprüfung: verhindert, dass persönliche Angaben ins öffentliche Repository gelangen.

Prüft (1) Autor und Committer jedes Commits und (2) alle versionierten Dateien auf E-Mail-Adressen.
Erlaubt sind nur die neutralen Adressen unten. Bricht mit Fehler ab, sobald etwas anderes auftaucht.
Aufruf: python skripte/datenschutz.py            (ganze Historie)
"""
import re, subprocess, sys

ERLAUBT_COMMIT = {
    "noreply@helvecalc.ch",
    "41898282+github-actions[bot]@users.noreply.github.com",  # Bot der Actions
}
# Adressen in Dateien, die erlaubt sind. LICENSE-holidays: unveränderter Copyright-Vermerk des
# Drittprojekts holidays (MIT-Lizenz verlangt ihn), öffentliche Adressen der dortigen Maintainer.
ERLAUBT_ALLE = set(ERLAUBT_COMMIT)
_HOLIDAYS = {"dr.prodigy.github@gmail.com", "ryanssdev@icloud.com"}
ERLAUBT_DATEI = {"LICENSE-holidays": _HOLIDAYS, "skripte/datenschutz.py": _HOLIDAYS}
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


fehler = []
for zeile in git("log", "--all", "--format=%h%x09%ae%x09%ce").splitlines():
    h, autor, committer = zeile.split("\t")
    for rolle, adr in (("Autor", autor), ("Committer", committer)):
        if adr not in ERLAUBT_COMMIT:
            fehler.append(f"Commit {h}: {rolle} mit nicht erlaubter Adresse")

for datei in git("ls-files").splitlines():
    try:
        text = open(datei, encoding="utf-8").read()
    except (UnicodeDecodeError, FileNotFoundError):
        continue
    for adr in set(EMAIL.findall(text)):
        if adr not in ERLAUBT_ALLE and adr not in ERLAUBT_DATEI.get(datei, set()):
            fehler.append(f"{datei}: nicht erlaubte E-Mail-Adresse")

if fehler:
    # Adressen selbst werden bewusst nicht ausgegeben, damit sie nicht im öffentlichen Log landen.
    print("Datenschutzprüfung fehlgeschlagen:\n- " + "\n- ".join(sorted(set(fehler))))
    sys.exit(1)
print("Datenschutzprüfung bestanden")
