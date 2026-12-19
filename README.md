# Index Log-Chart

Interaktive Charts für DAX, S&P 500, Nasdaq Composite und Nikkei 225. Reines HTML und JavaScript, keine Abhängigkeiten außer der Schrift von Google Fonts.

Drei Modi:

Die App startet mit einer Startseite, von der drei Analyse-Räume erreichbar sind. Jeder Raum hat eine eigene Adresse (`#trend`, `#bull-bear`, `#vergleich`), der Zurück-Pfeil und die Zurück-Taste des Browsers führen zur Startseite.

- **Trend:** Tagesschlusskurse auf logarithmischer Skala, Startpunkt wählbar (Standard 31.12.2008), Log-Regression mit ±1σ- und ±2σ-Kanal, gleitende Durchschnitte und Bollinger-Bänder. Unter dem Chart lässt sich ein eigener Kanal einstellen: vertikal verschieben, Steigung ändern (in Prozentpunkten pro Jahr, gedreht um die Kanalmitte), Breite in σ. „Zurücksetzen“ führt zum Regressionskanal zurück. Mit „Kanal einfrieren“ und „Regression einfrieren“ bleiben Kanal bzw. Regression bei Wechsel von Startpunkt und Zeitraum unverändert.
- **Bull & Bear:** Aufwärts- und Abwärtsphasen relativ zum 18-Monats-Durchschnitt der Monatsschlusskurse, in drei Ansichten: Phasen (mit Dauer in Monaten), Abweichung vom Schnitt in Prozent und kumulierte Rendite je Phase. Dazu Kennzahlen und eine sortierbare Phasenliste.

- **Vergleich:** Alle Indizes ab einem wählbaren Startpunkt (Standard 31.12.2008) auf 100 normiert, logarithmisch oder linear, mit Tooltip über alle Linien, Kennzahlen (Gesamt, pro Jahr, Schwankung, größter Rückgang) und Korrelation der Monatsrenditen. Indizes lassen sich in der Leiste ein- und ausblenden. Startet ein Index später als der Startpunkt, ist er an seinem ersten Tag 100.

Kanal-Einstellungen (inklusive eingefrorener Stände) und importierte CSV-Dateien werden je Index im Browser gespeichert. Zeichenwerkzeuge gibt es nicht mehr; früher gespeicherte Zeichnungen werden nicht mehr angezeigt.

## Bull & Bear: Definition

- Basis sind die Monatsschlusskurse (letzter Handelstag des Monats). Der laufende Monat zählt vorläufig mit.
- Bull-Phase: Monatsschluss liegt auf oder über dem einfachen 18-Monats-Durchschnitt. Bear-Phase: darunter. Eine Phase besteht aus aufeinanderfolgenden Monaten mit gleichem Zustand.
- Rendite einer Phase: Kursveränderung vom Monatsschluss vor Phasenbeginn bis zum Phasenende, ohne Dividenden.
- Mittelwerte (Dauer, Rendite) zählen nur abgeschlossene Phasen im sichtbaren Zeitraum.
- Das ±15 %-Band ist der Durchschnitt mal 1,15 und mal 0,85, die Zone in der Abweichungsansicht ist einstellbar (Standard unter −10 %).
- Der Bull-&-Bear-Modus braucht Daten mit mindestens einem Punkt pro Monat über mehrere Jahre. Mit den eingebauten Beispieldaten zeigt er nur einen Hinweis.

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
- Gespeichert werden Kurse ab 1950 (oder ab Beginn der Reihe, wenn sie später startet). Für Bull & Bear ist eine lange Historie nützlich.
- Beide Quellen ändern ihre Schnittstellen gelegentlich, und es gelten ihre Nutzungsbedingungen.
- Lokal testen: `python3 -m http.server` im Ordner starten und `http://localhost:8000` öffnen. Per `file://` kann der Browser `data/*.csv` nicht laden.
