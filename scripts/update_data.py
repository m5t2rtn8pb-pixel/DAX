#!/usr/bin/env python3
"""Laedt die DAX-Tagesschlusskurse (Stooq, ersatzweise Yahoo Finance) und schreibt data/dax.csv."""
import csv, datetime as dt, io, json, os, sys, time, urllib.request

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "dax.csv")
UA = {"User-Agent": "Mozilla/5.0 (dax-log-chart updater)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def from_stooq():
    txt = get("https://stooq.com/q/d/l/?s=%5Edax&i=d")
    rows = list(csv.DictReader(io.StringIO(txt)))
    return [(r["Date"], float(r["Close"])) for r in rows if r.get("Close") not in (None, "", "null")]


def from_yahoo():
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/%5EGDAXI"
           f"?period1=0&period2={int(time.time()) + 86400}&interval=1d")
    res = json.loads(get(url))["chart"]["result"][0]
    closes = res["indicators"]["quote"][0]["close"]
    out = []
    for ts, c in zip(res["timestamp"], closes):
        if c is not None:
            out.append((dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d"), float(c)))
    return out


def sane(rows):
    # Plausibilitaet: lange Historie, Start vor 2009, aktuelle Daten
    if len(rows) < 4000 or rows[0][0] > "2009-01-01":
        return False
    last = dt.date.fromisoformat(rows[-1][0])
    return (dt.date.today() - last).days < 10


def main():
    for name, fn in (("stooq", from_stooq), ("yahoo", from_yahoo)):
        try:
            rows = sorted(set(fn()))
            if sane(rows):
                break
            print(f"{name}: Daten unplausibel ({len(rows)} Zeilen)", file=sys.stderr)
        except Exception as e:
            print(f"{name}: Fehler {e}", file=sys.stderr)
    else:
        sys.exit("Keine Quelle lieferte brauchbare Daten. data/dax.csv bleibt unveraendert.")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        f.write("Date,Close\n")
        for d, c in rows:
            f.write(f"{d},{c:.2f}\n")
    print(f"{name}: {len(rows)} Zeilen, {rows[0][0]} bis {rows[-1][0]}")


if __name__ == "__main__":
    main()
