#!/usr/bin/env python3
"""
Testet den Zugriff auf typische Bundesamt-/Bund-Quellen von einem
GitHub-Actions-Server aus. Zweck: klaeren, ob echte Serversperren
bestehen oder ob bisherige Fehler nur an falschen URLs lagen.
Bricht bei keinem einzelnen Fehler ab, druckt am Ende eine Übersicht.
"""
import requests

TESTS = [
    ("opendata.swiss CKAN API (Suche)",
     "https://ckan.opendata.swiss/api/3/action/package_search?q=immobilien&rows=1"),
    ("BFS Hauptseite",
     "https://www.bfs.admin.ch/bfs/de/home.html"),
    ("BFS Asset-Download (Chart/PDF)",
     "https://www.bfs.admin.ch/asset/de/31185605"),
    ("BFS PXWeb/STAT-TAB Basis",
     "https://www.pxweb.bfs.admin.ch/"),
    ("swisstopo GeoAdmin API (bekannt funktionierend)",
     "https://api3.geo.admin.ch/rest/services/api/MapServer/ch.swisstopo-vd.ortschaftenverzeichnis_plz"),
    ("swisstopo Ortschaftenverzeichnis Download-Seite",
     "https://ogd.swisstopo.admin.ch/ch.swisstopo-vd.ortschaftenverzeichnis_plz?lang=de"),
    ("ESTV Steuerbelastung Hauptseite",
     "https://www.estv.admin.ch/estv/de/home.html"),
    ("data.geo.admin.ch (vermuteter Downloadserver)",
     "https://data.geo.admin.ch/ch.swisstopo-vd.ortschaftenverzeichnis_plz/"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; DatenAbgleichBot/1.0; +https://github.com/tonik1973-sys/Bundesamt-daten)"
}

print(f"{'STATUS':<8} {'BYTES':<10} BESCHREIBUNG / URL")
print("-" * 90)

ergebnisse = []
for beschreibung, url in TESTS:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=True)
        status = resp.status_code
        groesse = len(resp.content)
        ergebnisse.append((beschreibung, url, status, groesse, None))
        print(f"{status:<8} {groesse:<10} {beschreibung}")
    except Exception as e:
        ergebnisse.append((beschreibung, url, None, None, str(e)))
        print(f"{'FEHLER':<8} {'-':<10} {beschreibung} -- {e}")

print("-" * 90)
ok = sum(1 for _, _, s, _, _ in ergebnisse if s and s < 400)
print(f"Zusammenfassung: {ok}/{len(TESTS)} Quellen antworten mit Status < 400 (grundsaetzlich erreichbar).")
print("Hinweis: Status 200 heisst nur 'Server antwortet', nicht zwingend 'Inhalt ist die erwartete Datei'.")
