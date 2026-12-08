"""Build pokemon_champions.db from the raw Smogon stats and the events table.

Usage (from the repo root):
    python scripts/build_db.py

Inputs  (data/):
    raw/YYYY-MM_usage.csv   monthly usage table (one row per Pokemon)
    raw/YYYY-MM_chaos.json  Smogon "chaos" file (items, moves, teammates, counters)
    meta_events.csv         game updates: new Pokemon, Megas and items, with sources
Output:
    pokemon_champions.db    SQLite database with 8 tables
"""
import csv
import glob
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
EVENTS = os.path.join(ROOT, "data", "meta_events.csv")
OUT = os.path.join(ROOT, "pokemon_champions.db")

SCHEMA = """
CREATE TABLE months (month TEXT PRIMARY KEY, format TEXT, cutoff INTEGER, battles INTEGER);
CREATE TABLE usage (
  month TEXT, rank INTEGER, pokemon TEXT, usage_pct REAL,
  raw_count INTEGER, raw_pct REAL, real_count INTEGER, real_pct REAL,
  PRIMARY KEY (month, pokemon));
-- pct = share of this Pokemon's (weighted) sets that use the ability/item/move
CREATE TABLE abilities (month TEXT, pokemon TEXT, ability TEXT, pct REAL);
CREATE TABLE items     (month TEXT, pokemon TEXT, item TEXT,    pct REAL);
CREATE TABLE moves     (month TEXT, pokemon TEXT, move TEXT,    pct REAL);
-- pct = share of this Pokemon's teams that also include the teammate
CREATE TABLE teammates (month TEXT, pokemon TEXT, teammate TEXT, pct REAL);
-- n = matchups observed, p = score for the counter (higher = beats `pokemon` more often), d = std dev
CREATE TABLE counters  (month TEXT, pokemon TEXT, counter TEXT, n REAL, p REAL, d REAL);
CREATE TABLE meta_events (event_date TEXT, regulation TEXT, event_type TEXT,
                          name TEXT, stats_name TEXT, source_url TEXT);
"""


def load_month(con, month):
    # 1. Usage table
    with open(os.path.join(RAW, f"{month}_usage.csv"), newline="") as f:
        rows = [(month, int(r["Rank"]), r["Pokemon"], float(r["Usage_Pct"]),
                 int(r["Raw_Count"]), float(r["Raw_Pct"]),
                 int(r["Real_Count"]), float(r["Real_Pct"])) for r in csv.DictReader(f)]
    con.executemany("INSERT INTO usage VALUES (?,?,?,?,?,?,?,?)", rows)

    # 2. Chaos file: flatten nested JSON into long tables
    with open(os.path.join(RAW, f"{month}_chaos.json")) as f:
        d = json.load(f)
    info = d["info"]
    con.execute("INSERT INTO months VALUES (?,?,?,?)",
                (month, info["metagame"], info["cutoff"], info["number of battles"]))

    for mon, v in d["data"].items():
        # Every set has exactly one ability, so the ability weights add up to the
        # Pokemon's total (weighted) number of sets: use that to turn weights into %.
        total = sum(v["Abilities"].values()) or 1.0
        for table, key in (("abilities", "Abilities"), ("items", "Items"),
                           ("moves", "Moves"), ("teammates", "Teammates")):
            vals = [(month, mon, name, round(100 * w / total, 3))
                    for name, w in v[key].items()
                    if name and w / total >= 0.001]          # drop near-zero noise
            con.executemany(f"INSERT INTO {table} VALUES (?,?,?,?)", vals)
        cc = [(month, mon, c, x["n"], x["p"], x["d"])
              for c, x in v["Checks and Counters"].items()]
        con.executemany("INSERT INTO counters VALUES (?,?,?,?,?,?)", cc)


def main():
    if os.path.exists(OUT):
        os.remove(OUT)
    con = sqlite3.connect(OUT)
    con.executescript(SCHEMA)

    months = sorted(os.path.basename(p)[:7] for p in glob.glob(os.path.join(RAW, "*_usage.csv")))
    for month in months:
        load_month(con, month)

    with open(EVENTS, newline="") as f:
        r = csv.DictReader(f)
        con.executemany("INSERT INTO meta_events VALUES (?,?,?,?,?,?)",
                        [tuple(row[c] for c in r.fieldnames) for row in r])
    con.commit()

    print("Months loaded:", ", ".join(months))
    for t in ("months", "usage", "abilities", "items", "moves", "teammates", "counters", "meta_events"):
        print(f"  {t:<12}{con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>7} rows")
    con.close()


if __name__ == "__main__":
    main()
