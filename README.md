# Bundesamt-Daten -- automatisches Update

Dieses Repo haelt die Daten fuer die Wohnimmobilienpreisindex-App aktuell
und stellt sie als kostenlose, statische "API" bereit (kein eigener Server
noetig).

## Einmaliges Setup

1. Neues Repository auf GitHub anlegen (privat oder oeffentlich, deine Wahl --
   fuer die "API"-Nutzung per `raw.githubusercontent.com` muss es
   **oeffentlich** sein, sonst brauchst du zusaetzlich ein Access-Token).
2. Diesen kompletten Ordnerinhalt hochladen (per `git push` oder ueber
   "Add file" -> "Upload files" im GitHub-Web-Interface).
3. Im Repo unter "Settings" -> "Actions" -> "General" -> "Workflow
   permissions": **"Read and write permissions"** aktivieren (sonst darf
   der automatische Lauf keine Aenderungen committen).
4. Fertig. Der Workflow läuft ab jetzt automatisch quartalsweise, zusaetzlich
   manuell ausloesbar unter dem "Actions"-Tab -> "Bundesamt-Daten
   aktualisieren" -> "Run workflow".

## Was automatisch geht, was nicht

**Automatisch (kein Zutun noetig):**
- PLZ-Ortschaftenverzeichnis (swisstopo) -- *sofern die Download-URL in
  `scripts/fetch_plz.py` noch stimmt, siehe Warnhinweis im Skript. Beim
  ersten Lauf im "Actions"-Tab pruefen, ob der Schritt "PLZ-
  Ortschaftenverzeichnis live abrufen" gruen oder mit Warnung durchlaeuft.*
- Verknuepfung PLZ -> Gegend (100% automatisch, getestete Logik).

**Manuell (BFS-Seiten sind fuer automatisierte Anfragen gesperrt):**
- BFS-Gemeindetypologie: neue Version herunterladen von
  https://www.bfs.admin.ch/bfs/de/home/statistiken/raum-umwelt/nomenklaturen/gemtyp.html ,
  als `data/gemeindetypologie_roh.xlsx` ins Repo hochladen (ersetzt die alte
  Datei). Der Workflow laeuft dann automatisch los (push-Trigger) und
  aktualisiert `data/gemeinde_gt.json` und `data/plz_gegend.json`.
- BFS-Wohnimmobilienpreisindex (IMPI): neue Version (Tabelle
  su-q-05_06_03_01_02) herunterladen von bfs.admin.ch, `data/impi.json`
  muss aktuell noch manuell im Chat mit Claude neu erzeugt werden (die
  Umwandlungslogik dafuer ist noch nicht als Skript hier hinterlegt --
  auf Wunsch baue ich `scripts/verarbeite_impi.py` nach demselben Muster
  wie `verknuepfe_plz_gegend.py` nach).

## Die Daten als "API" nutzen

Sobald das Repo oeffentlich auf GitHub liegt, sind die Dateien unter einer
festen URL erreichbar, CORS-offen, direkt per `fetch()` aus jeder App
nutzbar:

```
https://raw.githubusercontent.com/DEIN-NUTZERNAME/DEIN-REPO-NAME/main/data/impi.json
https://raw.githubusercontent.com/DEIN-NUTZERNAME/DEIN-REPO-NAME/main/data/plz_gegend.json
https://raw.githubusercontent.com/DEIN-NUTZERNAME/DEIN-REPO-NAME/main/data/gemeinde_gt.json
```

In der PWA (`ui.html`) koennte das den fest eingebauten `IMPI`/`PLZ_ZU_GEGEND`-
Block ersetzen durch einen `fetch()`-Aufruf beim Start. Das wuerde bedeuten:
kein manuelles Neu-Bauen der App mehr noetig, sie zieht sich die aktuellen
Zahlen selbst. Sag Bescheid, wenn ich das so umbauen soll.

## Ordnerstruktur

```
.github/workflows/update-data.yml   Zeitplan + Ablauf
scripts/fetch_plz.py                 Live-Abruf swisstopo (ungetestete URL, siehe Skript)
scripts/verknuepfe_plz_gegend.py     Verarbeitung/Verknuepfung (getestet)
data/*.json                          Aktueller Datenbestand (Startwerte bereits enthalten)
requirements.txt                     Python-Abhaengigkeiten
```
