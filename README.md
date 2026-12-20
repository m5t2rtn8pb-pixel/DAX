# FinCharks

FinCharks: interaktive Charts für DAX, S&P 500, Nasdaq Composite und Nikkei 225. Reines HTML und JavaScript, keine Abhängigkeiten außer der Schrift von Google Fonts.

Die App startet mit einer Startseite, auf der die Analyse-Räume als Karussell liegen: die gewählte Kachel groß in der Mitte, die Nachbarn kleiner. Durchblättern per Wischen, Mausziehen, Pfeilknöpfen oder Pfeiltasten. Ein Klick auf eine Nachbarkachel rückt sie in die Mitte, ein Klick auf die mittlere öffnet den Raum. Weitere Räume lassen sich als zusätzliche Kachel einfügen. Jeder Raum hat eine eigene Adresse (`#trend`, `#bull-bear`, `#anleihen`, `#vergleich`), der Zurück-Pfeil und die Zurück-Taste des Browsers führen zur Startseite.

- **Trend:** Tagesschlusskurse auf logarithmischer Skala, Startpunkt wählbar (Standard 31.12.2008), Log-Regression mit ±1σ- und ±2σ-Kanal, gleitende Durchschnitte und Bollinger-Bänder. Unter dem Chart lässt sich ein eigener Kanal einstellen: vertikal verschieben, Steigung ändern (in Prozentpunkten pro Jahr, gedreht um die Kanalmitte), Breite in σ. „Zurücksetzen“ führt zum Regressionskanal zurück. Mit „Kanal einfrieren“ und „Regression einfrieren“ bleiben Kanal bzw. Regression bei Wechsel von Startpunkt und Zeitraum unverändert.
- **Bull & Bear:** Aufwärts- und Abwärtsphasen relativ zum 18-Monats-Durchschnitt der Monatsschlusskurse, in drei Ansichten: Phasen (mit Dauer in Monaten), Abweichung vom Schnitt in Prozent und kumulierte Rendite je Phase. Dazu Kennzahlen und eine sortierbare Phasenliste.

- **Anleihen:** Renditen 10-jähriger US-Treasuries und deutscher Bundesanleihen sowie der Anleihen-ETF TLT. Renditen laufen auf linearer Skala (sie können null oder negativ sein), TLT als Kurs auf logarithmischer Skala. Dazu Startpunkt, Zoom, gleitende Durchschnitte und Bollinger-Bänder. Regression und eigener Kanal gibt es nur für TLT. Die Räume Trend, Bull & Bear und Vergleich zeigen weiterhin nur die vier Indizes.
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
4. Unter Actions den Workflow "Update index data" einmal mit "Run workflow" starten. Er legt `data/dax.csv`, `spx.csv`, `ixic.csv`, `n225.csv`, `us10y.csv`, `de10y.csv` und `tlt.csv` an und wiederholt sich werktags automatisch.

Die Seite lädt beim Start die Dateien in `data/`. Fehlt eine, nutzt sie für diesen Index einen früher importierten CSV-Stand aus dem Browser oder die eingebauten Beispieldaten (nur Jahresschlusskurse, ohne Gewähr).

## Daten

| Index | Stooq | Yahoo Finance | Datei |
|---|---|---|---|
| DAX | `^dax` | `^GDAXI` | `data/dax.csv` |
| S&P 500 | `^spx` | `^GSPC` | `data/spx.csv` |
| Nasdaq Composite | `^ndq` | `^IXIC` | `data/ixic.csv` |
| Nikkei 225 | `^nkx` | `^N225` | `data/n225.csv` |
| TLT (US-Staatsanleihen 20+ J.) | `tlt.us` | `TLT` | `data/tlt.csv` |

Renditen (Prozent, Tageswerte):

| Reihe | Quellen in dieser Reihenfolge | Datei |
|---|---|---|
| US 10 Jahre | FRED `DGS10`, Stooq `10yusy.b`, Yahoo `^TNX` | `data/us10y.csv` |
| Deutschland 10 Jahre | Stooq `10ydey.b`, ersatzweise EZB-Renditekurve Euro-Raum (AAA, 10 Jahre) | `data/de10y.csv` |

Die EZB-Reihe ist nur eine Näherung an die Bundesrendite und liegt einige Zehntel Prozentpunkte daneben. Die Stooq-Symbole für Renditen und TLT sind nicht getestet. Schlägt eine Quelle fehl, steht der Grund im Log des Workflows. Einen Bund-Future habe ich nicht aufgenommen: Futures-Reihen haben Rollsprünge, und das Symbol ließ sich nicht prüfen. Weitere Anleihen-ETFs lassen sich in `scripts/update_data.py` (`INSTRUMENTS`) und in der App (`INDICES`, mit `group: 'bond'`) ergänzen.

- `scripts/update_data.py` versucht erst Stooq, dann Yahoo. Jede Quelle wird geprüft: ausreichend lange und aktuelle Historie und ein bekannter Referenzkurs vom Ende 2008. So fällt ein falsches Symbol auf.
- Schlägt ein Index fehl, bleibt seine alte Datei bestehen, die anderen werden trotzdem gespeichert. Der Workflow zeigt dann eine Warnung. Nur wenn alle fehlschlagen, endet er mit Fehler.
- Gespeichert werden Kurse ab 1950 (oder ab Beginn der Reihe, wenn sie später startet). Für Bull & Bear ist eine lange Historie nützlich.
- Beide Quellen ändern ihre Schnittstellen gelegentlich, und es gelten ihre Nutzungsbedingungen.
- Lokal testen: `python3 -m http.server` im Ordner starten und `http://localhost:8000` öffnen. Per `file://` kann der Browser `data/*.csv` nicht laden.

## Logo und Icon

Logo und Icon liegen in `assets/`. Die App bettet sie direkt in `index.html` ein (Favicon und Apple-Touch-Icon in 192 px); `fincharks-icon-512.png` ist für andere Zwecke gedacht, etwa ein Vorschaubild.
