# DAX Log-Chart

Interaktiver Chart der DAX-Tagesschlusskurse auf logarithmischer Skala (Startpunkt wählbar, Standard 31.12.2008) mit Trendlinien, Kanal, Fibonacci, Log-Regression, gleitenden Durchschnitten und Bollinger-Bändern. Reines HTML und JavaScript, keine Abhängigkeiten außer der Schrift von Google Fonts.

## Hosten auf GitHub Pages

1. Neues Repository anlegen und diese Dateien pushen.
2. Unter Settings > Pages "Deploy from a branch", Branch `main`, Ordner `/ (root)` wählen.
3. Unter Actions den Workflow "Update DAX data" einmal mit "Run workflow" starten. Er legt `data/dax.csv` an und wiederholt sich werktags automatisch.

Die Seite lädt beim Start `data/dax.csv`. Fehlt die Datei, nutzt sie einen früher importierten CSV-Stand aus dem Browser oder die eingebauten Beispieldaten (nur Jahresschlusskurse, ohne Gewähr).

## Hinweise

- `scripts/update_data.py` holt die Daten von Stooq und ersatzweise von Yahoo Finance. Beide Quellen ändern ihre Schnittstellen gelegentlich. Schlägt der Workflow fehl, bleibt die alte Datei unverändert. Die Nutzungsbedingungen der Quellen gelten für dich als Betreiber.
- Lokal testen: `python3 -m http.server` im Ordner starten und `http://localhost:8000` öffnen. Beim Öffnen per `file://` kann der Browser `data/dax.csv` nicht laden.
- Falls GitHub Pages nach dem automatischen Commit nicht neu baut, den Workflow-Lauf im Actions-Tab prüfen oder einen Deploy manuell anstoßen.
