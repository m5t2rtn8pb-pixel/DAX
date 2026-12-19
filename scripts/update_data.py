#!/usr/bin/env python3
"""Laedt Tagesschlusskurse (Stooq, ersatzweise Yahoo Finance) fuer mehrere Indizes nach data/<id>.csv."""
import csv, datetime as dt, io, json, os, sys, time, urllib.parse, urllib.request

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
UA = {"User-Agent": "Mozilla/5.0 (index-log-chart updater)"}
START = "1990-01-01"  # aeltere Daten werden nicht gespeichert, das haelt die Dateien klein

# ref: bekannter Schlusskurs, mit dem ein falsches Symbol erkannt wird
INDICES = {
    "dax":  dict(stooq="^dax", yahoo="^GDAXI", ref=("2008-12-30", 4810.20)),
    "spx":  dict(stooq="^spx", yahoo="^GSPC",  ref=("2008-12-31", 903.25)),
    "ixic": dict(stooq="^ndq", yahoo="^IXIC",  ref=("2008-12-31", 1577.03)),
    "n225": dict(stooq="^nkx", yahoo="^N225",  ref=("2008-12-30", 8859.56)),
}


def get(url):
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3)


def from_stooq(cfg):
    txt = get("https://stooq.com/q/d/l/?s=%s&i=d" % urllib.parse.quote(cfg["stooq"]))
    rows = csv.DictReader(io.StringIO(txt))
    return [(r["Date"], float(r["Close"])) for r in rows if r.get("Close") not in (None, "", "null")]


def from_yahoo(cfg):
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=0&period2=%d&interval=1d"
           % (urllib.parse.quote(cfg["yahoo"]), int(time.time()) + 86400))
    res = json.loads(get(url))["chart"]["result"][0]
    closes = res["indicators"]["quote"][0]["close"]
    return [(dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d"), float(c))
            for t, c in zip(res["timestamp"], closes) if c is not None]


def sane(rows, cfg):
    if len(rows) < 3000 or rows[0][0] > "2008-12-31":
        return "zu wenig oder zu junge Historie"
    if (dt.date.today() - dt.date.fromisoformat(rows[-1][0])).days > 10:
        return "Daten nicht aktuell"
    d, v = cfg["ref"]
    got = dict(rows).get(d)
    if got is None or abs(got / v - 1) > 0.02:
        return "Referenzkurs vom %s passt nicht (%s statt %s), vermutlich falsches Symbol" % (d, got, v)
    return None


def update(name, cfg):
    for src, fn in (("stooq", from_stooq), ("yahoo", from_yahoo)):
        try:
            rows = sorted(set(fn(cfg)))
            problem = sane(rows, cfg)
            if problem:
                print("%s/%s: %s" % (name, src, problem), file=sys.stderr)
                continue
        except Exception as e:
            print("%s/%s: Fehler %s" % (name, src, e), file=sys.stderr)
            continue
        rows = [r for r in rows if r[0] >= START]
        os.makedirs(DATA, exist_ok=True)
        with open(os.path.join(DATA, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            f.write("Date,Close\n")
            for d, c in rows:
                f.write("%s,%.2f\n" % (d, c))
        print("%s: %d Zeilen von %s, %s bis %s" % (name, len(rows), src, rows[0][0], rows[-1][0]))
        return True
    return False


def main():
    failed = []
    for name, cfg in INDICES.items():
        if not update(name, cfg):
            failed.append(name)
        time.sleep(1)
    for name in failed:
        print("::warning::%s wurde nicht aktualisiert, die alte Datei bleibt bestehen" % name)
    if len(failed) == len(INDICES):
        sys.exit("Keine Quelle lieferte brauchbare Daten.")


if __name__ == "__main__":
    main()
