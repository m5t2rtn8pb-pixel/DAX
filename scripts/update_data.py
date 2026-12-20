#!/usr/bin/env python3
"""Laedt Tagesschlusswerte nach data/<id>.csv.

Indizes und ETFs: Stooq, ersatzweise Yahoo Finance.
Renditen: FRED (US), Stooq und EZB (Deutschland bzw. Euro-Raum).
Jede Quelle wird mit einem bekannten Referenzwert vom Ende 2008 geprueft, damit ein falsches
Symbol nicht unbemerkt Daten ueberschreibt.
"""
import csv, datetime as dt, io, json, os, sys, time, urllib.parse, urllib.request

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
UA = {"User-Agent": "Mozilla/5.0 (index-log-chart updater)"}
START = "1950-01-01"  # aeltere Daten werden nicht gespeichert, das haelt die Dateien klein


def get(url):
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3)


def stooq(sym):
    def fn():
        txt = get("https://stooq.com/q/d/l/?s=%s&i=d" % urllib.parse.quote(sym))
        rows = csv.DictReader(io.StringIO(txt))
        return [(r["Date"], float(r["Close"])) for r in rows if r.get("Close") not in (None, "", "null")]
    return "stooq " + sym, fn


def yahoo(sym):
    def fn():
        url = ("https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=0&period2=%d&interval=1d"
               % (urllib.parse.quote(sym), int(time.time()) + 86400))
        res = json.loads(get(url))["chart"]["result"][0]
        closes = res["indicators"]["quote"][0]["close"]
        return [(dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d"), float(c))
                for t, c in zip(res["timestamp"], closes) if c is not None]
    return "yahoo " + sym, fn


def fred(series):
    def fn():
        txt = get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=%s" % series)
        rows = list(csv.reader(io.StringIO(txt)))[1:]
        return [(r[0], float(r[1])) for r in rows if len(r) > 1 and r[1] not in ("", ".")]
    return "fred " + series, fn


def ecb_yield_curve():
    """Rendite 10 Jahre, Euro-Raum, Auktionen mit AAA-Rating (Naeherung fuer Bundesanleihen)."""
    def fn():
        url = "https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y?format=csvdata"
        rows = csv.DictReader(io.StringIO(get(url)))
        return [(r["TIME_PERIOD"], float(r["OBS_VALUE"])) for r in rows if r.get("OBS_VALUE") not in (None, "")]
    return "ezb euro-aaa 10y", fn


# ref = (Datum, Wert, Toleranz, "abs" oder "rel"); dec = Nachkommastellen in der CSV
INSTRUMENTS = {
    "dax":   dict(src=[stooq("^dax"), yahoo("^GDAXI")], ref=("2008-12-30", 4810.20, .02, "rel"), dec=2),
    "spx":   dict(src=[stooq("^spx"), yahoo("^GSPC")],  ref=("2008-12-31", 903.25, .02, "rel"), dec=2),
    "ixic":  dict(src=[stooq("^ndq"), yahoo("^IXIC")],  ref=("2008-12-31", 1577.03, .02, "rel"), dec=2),
    "n225":  dict(src=[stooq("^nkx"), yahoo("^N225")],  ref=("2008-12-30", 8859.56, .02, "rel"), dec=2),
    "us10y": dict(src=[fred("DGS10"), stooq("10yusy.b"), yahoo("^TNX")], ref=("2008-12-31", 2.21, .35, "abs"), dec=3),
    "de10y": dict(src=[stooq("10ydey.b"), ecb_yield_curve()], ref=("2008-12-30", 2.95, .8, "abs"), dec=3),
    "tlt":   dict(src=[stooq("tlt.us"), yahoo("TLT")], ref=("2008-12-31", 111.8, .15, "rel"), dec=2),
}


def sane(rows, cfg):
    if len(rows) < 3000 or rows[0][0] > "2008-12-31":
        return "zu wenig oder zu junge Historie"
    if (dt.date.today() - dt.date.fromisoformat(rows[-1][0])).days > 10:
        return "Daten nicht aktuell"
    d, v, tol, mode = cfg["ref"]
    near = [r for r in rows if r[0] <= d][-1:]
    if not near or (dt.date.fromisoformat(d) - dt.date.fromisoformat(near[0][0])).days > 5:
        return "kein Wert um den %s" % d
    got = near[0][1]
    off = abs(got / v - 1) if mode == "rel" else abs(got - v)
    if off > tol:
        return "Referenzwert vom %s passt nicht (%s statt etwa %s), vermutlich falsches Symbol" % (d, got, v)
    return None


def update(name, cfg):
    for label, fn in cfg["src"]:
        try:
            rows = sorted(set(fn()))
            problem = sane(rows, cfg)
            if problem:
                print("%s/%s: %s" % (name, label, problem), file=sys.stderr)
                continue
        except Exception as e:
            print("%s/%s: Fehler %s" % (name, label, e), file=sys.stderr)
            continue
        rows = [r for r in rows if r[0] >= START]
        os.makedirs(DATA, exist_ok=True)
        with open(os.path.join(DATA, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            f.write("Date,Close\n")
            for d, c in rows:
                f.write("%s,%.*f\n" % (d, cfg["dec"], c))
        print("%s: %d Zeilen von %s, %s bis %s" % (name, len(rows), label, rows[0][0], rows[-1][0]))
        return True
    return False


def main():
    failed = []
    for name, cfg in INSTRUMENTS.items():
        if not update(name, cfg):
            failed.append(name)
        time.sleep(1)
    for name in failed:
        print("::warning::%s wurde nicht aktualisiert, die alte Datei bleibt bestehen" % name)
    if len(failed) == len(INSTRUMENTS):
        sys.exit("Keine Quelle lieferte brauchbare Daten.")


if __name__ == "__main__":
    main()
