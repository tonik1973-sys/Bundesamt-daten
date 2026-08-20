#!/usr/bin/env python3
"""
Verarbeitet die BFS-Tabelle "Schweizerischer Wohnimmobilienpreisindex"
(su-q-05_06_03_01_02, Excel) zu data/impi.json.

BFS liefert diese Tabelle nur als Excel/PDF-Publikation, kein Live-API-
Cube mit stabiler URL gefunden. Deshalb weiterhin manueller Upload der
Rohdatei noetig, dieses Skript automatisiert nur die Verarbeitung danach.

Erwartet: impi_roh.xlsx im Hauptverzeichnis.
Schreibt: data/impi.json
"""
import json
import os
import sys

try:
    import openpyxl
except ImportError:
    print("FEHLER: openpyxl fehlt. pip install openpyxl", file=sys.stderr)
    sys.exit(1)

IN_PATH = "impi_roh.xlsx"
OUT_PATH = "data/impi.json"


def main():
    if not os.path.exists(IN_PATH):
        print(f"FEHLER: {IN_PATH} nicht gefunden.", file=sys.stderr)
        print("Neue Version herunterladen von bfs.admin.ch (Tabelle", file=sys.stderr)
        print("su-q-05_06_03_01_02) und als impi_roh.xlsx hochladen.", file=sys.stderr)
        sys.exit(1)

    wb = openpyxl.load_workbook(IN_PATH, data_only=True)
    ws = wb["T2"]

    rows = []
    for row in ws.iter_rows(min_row=12, max_row=200, values_only=True):
        label = row[0]
        if not label:
            continue
        if row[1] is None:
            continue
        rows.append({
            "q": label.strip(),
            "total": {"all": row[1], "gt1": row[2], "gt2": row[3], "gt3": row[4], "gt4": row[5], "gt5": row[6]},
            "efh":   {"all": row[7], "gt1": row[8], "gt2": row[9], "gt3": row[10], "gt4": row[11], "gt5": row[12]},
            "egw":   {"all": row[13], "gt1": row[14], "gt2": row[15], "gt3": row[16], "gt4": row[17], "gt5": row[18]},
        })

    if len(rows) < 10:
        print(f"WARNUNG: nur {len(rows)} Quartale gefunden, erwartet >30.", file=sys.stderr)
        print("Pruefen ob Blattname/Spalten sich in neuer BFS-Version geaendert haben.", file=sys.stderr)

    os.makedirs("data", exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)

    print(f"OK: {len(rows)} Quartale -> {OUT_PATH}")


if __name__ == "__main__":
    main()
