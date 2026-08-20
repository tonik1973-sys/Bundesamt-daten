#!/usr/bin/env python3
"""
Holt das Amtliche Ortschaftenverzeichnis (PLZ -> BFS-Gemeindenummer) von
swisstopo.

WICHTIG: Die DOWNLOAD_URL unten ist UNGETESTET (ich habe in meiner
Umgebung keinen Netzwerkzugriff und konnte sie nicht verifizieren).
Bitte vor dem ersten produktiven Lauf einmal manuell pruefen:
1. https://www.swisstopo.admin.ch/de/amtliches-ortschaftenverzeichnis
   oeffnen, "CSV" waehlen, Download-Button anschauen (Browser-
   Entwicklertools -> Netzwerk-Tab -> tatsaechliche Ziel-URL kopieren).
2. Falls abweichend von unten: DOWNLOAD_URL entsprechend anpassen.
Der Workflow bricht kontrolliert ab und sagt dir, wenn es nicht
funktioniert, statt still falsche Daten zu erzeugen.
"""
import csv
import io
import sys
import zipfile
import requests

# Direktlink zur CSV/LV95-Variante des Ortschaftenverzeichnisses.
# Quelle: https://www.swisstopo.admin.ch/de/amtliches-ortschaftenverzeichnis
DOWNLOAD_URL = "https://data.geo.admin.ch/ch.swisstopo-vd.ortschaftenverzeichnis_plz/ortschaftenverzeichnis_plz_2056_csv.zip"

OUT_PATH = "data/plz_ortschaften_roh.csv"


def main():
    resp = requests.get(DOWNLOAD_URL, timeout=30)
    if resp.status_code != 200:
        print(f"FEHLER: Download fehlgeschlagen, Status {resp.status_code}", file=sys.stderr)
        print("Moegliche Ursachen: URL hat sich geaendert, oder Server blockt", file=sys.stderr)
        print("automatisierte Anfragen. In dem Fall: Datei manuell laden von", file=sys.stderr)
        print("https://www.swisstopo.admin.ch/de/amtliches-ortschaftenverzeichnis", file=sys.stderr)
        print("und als data/plz_ortschaften_roh.csv ablegen.", file=sys.stderr)
        sys.exit(1)

    with zipfile.ZipFile(io.BytesIO(resp.content)) as z:
        csv_name = next(n for n in z.namelist() if n.endswith(".csv"))
        with z.open(csv_name) as f:
            content = f.read().decode("utf-8-sig")

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(content)

    rows = len(content.splitlines()) - 1
    print(f"OK: {rows} Zeilen geschrieben nach {OUT_PATH}")


if __name__ == "__main__":
    main()
