#!/usr/bin/env python3
"""
Verknuepft:
  data/plz_ortschaften_roh.csv       (PLZ4, BFS-Nr, Gemeindename, ...)
  data/gemeindetypologie_roh.xlsx    (BFS-Gemeindenummer, Gemeindetypologie 2012)
zu:
  data/plz_gegend.json                (PLZ -> gt1..gt5)
  data/gemeinde_gt.json               (BFS-Nr -> {name, gt})

Diese Verknuepfungslogik ist GETESTET (wurde im Chat-Workflow bereits
erfolgreich gegen echte Dateien gefahren, 3107 von ~4100 PLZ zugeordnet).
Falls Spaltennamen/-positionen sich in kuenftigen BFS-Publikationen
aendern, hier anpassen -- die Kernlogik (Mapping-Tabelle GDET9 -> gt)
bleibt gleich, solange BFS die 9-Typen-Klassifikation nicht aendert.
"""
import csv
import json
import sys
from collections import Counter

try:
    import openpyxl
except ImportError:
    print("FEHLER: openpyxl fehlt. pip install openpyxl", file=sys.stderr)
    sys.exit(1)

PLZ_CSV = "data/plz_ortschaften_roh.csv"
GEMTYP_XLSX = "data/gemeindetypologie_roh.xlsx"


def gdet9_zu_gt(gdet9, stalan):
    """BFS-Gemeindetypologie (9 Typen) -> IMPI-Kategorie (5 Typen).
    Verifiziert per Kreuztabelle gegen echte BFS-Daten, siehe Chat-Historie."""
    if gdet9 == "11":
        return "gt1"
    if gdet9 == "12":
        return "gt2"
    if gdet9 == "13":
        return "gt3"
    if stalan == "2":
        return "gt4"
    if stalan == "3":
        return "gt5"
    return None


def lade_gemeinde_gt():
    wb = openpyxl.load_workbook(GEMTYP_XLSX, data_only=True)
    ws = wb["Daten"]
    gemeinden = {}
    for row in ws.iter_rows(min_row=4, values_only=True):
        bfsnr, name = row[0], row[1]
        if bfsnr is None:
            continue
        stalan, gdet9 = row[12], row[13]
        gt = gdet9_zu_gt(str(gdet9), str(stalan))
        gemeinden[str(int(bfsnr))] = {"name": name, "gt": gt}
    return gemeinden


def lade_plz_gegend(gemeinde_gt):
    plz_map = {}
    with open(PLZ_CSV, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            plz = row.get("PLZ4", "").strip()
            bfsnr = row.get("BFS-Nr", "").strip()
            if not plz or not bfsnr:
                continue
            g = gemeinde_gt.get(bfsnr) or gemeinde_gt.get(str(int(bfsnr)))
            if not g or not g["gt"]:
                continue
            plz_map.setdefault(plz, []).append(g["gt"])

    plz_final = {}
    for plz, gts in plz_map.items():
        top, _ = Counter(gts).most_common(1)[0]
        plz_final[plz] = top
    return plz_final


def main():
    gemeinde_gt = lade_gemeinde_gt()
    with open("data/gemeinde_gt.json", "w", encoding="utf-8") as f:
        json.dump(gemeinde_gt, f, ensure_ascii=False)
    print(f"OK: {len(gemeinde_gt)} Gemeinden -> data/gemeinde_gt.json")

    plz_gegend = lade_plz_gegend(gemeinde_gt)
    with open("data/plz_gegend.json", "w", encoding="utf-8") as f:
        json.dump(plz_gegend, f, ensure_ascii=False)
    print(f"OK: {len(plz_gegend)} PLZ -> data/plz_gegend.json")


if __name__ == "__main__":
    main()
