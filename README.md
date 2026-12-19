# Index Log-Chart

Interaktiver Chart der Tagesschlusskurse von DAX, S&P 500, Nasdaq Composite und Nikkei 225 auf logarithmischer Skala. Der Startpunkt ist wählbar (Standard 31.12.2008). Dazu Trendlinie, Kanal, Fibonacci, Log-Regression, gleitende Durchschnitte und Bollinger-Bänder. Reines HTML und JavaScript, keine Abhängigkeiten außer der Schrift von Google Fonts.

Zeichnungen und importierte CSV-Dateien werden je Index im Browser gespeichert.

## Hosten auf GitHub Pages

1. Neues Repository anlegen und diese Dateien pushen. Der versteckte Ordner `.github` muss dabei sein.
2. Unter Settings > Pages "Deploy from a branch", Branch `main`, Ordner `/ (root)` wählen.
3. Unter Settings > Actions > General > Workflow permissions "Read and write permissions" aktivieren.
4. Unter Actions den Workflow "Update index data" einmal mit "Run workflow" starten. Er legt `data/dax.csv`, `data/spx.csv`, `data/ixic.csv` und `data/n225.csv` an und wiederholt sich werktags automatisch.

Die Seite lädt beim Start die vier Dateien in `data/`. Fehlt eine, nutzt sie für diesen Index einen früher importierten CSV-Stand aus dem Browser oder die eingebauten Beispieldaten (nur Jahresschlusskurse, ohne Gewähr).

## Daten

| Index | Stooq | Yahoo Finance | Datei |
|---|---|---|---|
| DAX | `^dax` | `^GDAXI` | `data/dax.csv` |
| S&P 500 | `^spx` | `^GSPC` | `data/spx.csv` |
| Nasdaq Composite | `^ndq` | `^IXIC` | `data/ixic.csv` |
| Nikkei 225 | `^nkx` | `^N225` | `data/n225.csv` |

- `scripts/update_data.py` versucht erst Stooq, dann Yahoo. Jede Quelle wird geprüft: ausreichend lange und aktuelle Historie und ein bekannter Referenzkurs vom Ende 2008. So fällt ein falsches Symbol auf.
- Schlägt ein Index fehl, bleibt seine alte Datei bestehen, die anderen werden trotzdem gespeichert. Der Workflow zeigt dann eine Warnung. Nur wenn alle vier fehlschlagen, endet er mit Fehler.
- Gespeichert werden Kurse ab 1990.
- Beide Quellen ändern ihre Schnittstellen gelegentlich, und es gelten ihre Nutzungsbedingungen.
- Lokal testen: `python3 -m http.server` im Ordner starten und `http://localhost:8000` öffnen. Per `file://` kann der Browser `data/*.csv` nicht laden.
