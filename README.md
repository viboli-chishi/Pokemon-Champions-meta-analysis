# Pokémon Champions Meta Analysis (Sep–Nov 2026)

How did the competitive singles meta of **Pokémon Champions** change after the Regulation M-C update, and **why**?

This project uses SQL to analyze 3 months of ladder data (**about 211,000 battles**) from Smogon's public usage statistics. It tracks how players responded when new Pokémon, Mega Evolutions and held items were added to the game.

![Usage of the 6 new Megas, Sep–Nov 2026](reports/new_megas_trend.png)

## Key findings

**1. New Megas spike at launch, then settle.**
Five of the six Megas added in Regulation M-C (9 Sep 2026) peaked in their launch month and then declined. Mega Salamence fell from **40.8%** usage to **20.0%** but stayed in the top 5. **Mega Garchomp Z was the only new Mega to grow** (7.5% → 13.6%). It is also one of Mega Salamence's best counters in Smogon's checks & counters data.
→ [`sql/01_new_megas_trend.sql`](sql/01_new_megas_trend.sql)

**2. November's biggest shift: Steel types fell while Mega Charizard Y doubled.**
From October to November, the two biggest drops among popular Pokémon were Archaludon (**−11.9 pts**) and Gholdengo (**−10.0 pts**), both Steel types. The biggest riser was Mega Charizard Y (**+7.4 pts**, 7.6% → 15.0%), a Fire type with a type advantage over Steel. October's counters data rated it a strong check to Archaludon. *This is a hypothesis supported by the data, not a proven cause.*
→ [`sql/02_month_over_month_change.sql`](sql/02_month_over_month_change.sql)

**3. Mega Charizard Y's rise came with a Primarina partnership.**
The share of Charizard-Y teams that also ran Primarina grew from **25% → 42% → 68%**. Primarina's own usage stayed flat (~34%), so the pair's *lift* (how much more often they appear together than chance) rose from **0.74 to 1.94**: a new core formed.
→ [`sql/03_charizard_primarina_core.sql`](sql/03_charizard_primarina_core.sql)

| Month | Charizard-Y usage | % of its teams with Primarina | Lift |
|---|---|---|---|
| Sep | 5.1% | 24.9% | 0.74 |
| Oct | 7.6% | 42.1% | 1.24 |
| Nov | 15.0% | 67.6% | 1.94 |

**4. Only 2 of the 12 new held items were really adopted.**
Rocky Helmet (**4.4%** of all Pokémon on ladder teams in November) and Air Balloon (**3.6%**) caught on. The four terrain Seeds, highlighted as notable additions at launch, stayed **under 0.3%** each by November, and five of the 12 items were below 0.1%.
→ [`sql/04_new_item_adoption.sql`](sql/04_new_item_adoption.sql)

## Excel report

[`reports/meta_report.xlsx`](reports/meta_report.xlsx): monthly report of the top 20 Pokémon (built with `SUMIFS` from the raw data sheet, with month-over-month change), the new-Mega trend with a line chart, and new-item adoption with a bar chart.

## Data

| Source | What | Link |
|---|---|---|
| Smogon usage stats | Monthly usage, items, moves, teammates and counters for `gen9championsbssregmc`, 1630 rating cutoff (Sep, Oct, Nov 2026) | [smogon.com/stats](https://www.smogon.com/stats/) |
| Bulbagarden | Pokémon, Megas and items added in Regulation M-C | [link](https://bulbagarden.net/threads/pokemon-champions-regulation-set-m-c-details-23-new-pokemon-6-mega-evolutions-and-12-held-items.311506/) |
| PokéOS | Pokémon, Megas and items added in Regulation M-D | [link](https://www.pokeos.com/news/2066/Pok%C3%A9mon+Champions+Regulation+M-D:+New+Pok%C3%A9mon,+Megas+and+Items) |

All three months use the same ruleset (Regulation M-C), so changes in usage reflect players adapting to each other, not rule changes.

## Database

`scripts/build_db.py` flattens Smogon's nested JSON into relational tables and loads everything into SQLite (`pokemon_champions.db`).

| Table | Rows | Description |
|---|---|---|
| `months` | 3 | Battles per month |
| `usage` | 972 | Rank and usage % of each Pokémon per month |
| `abilities` | 1,382 | % of a Pokémon's sets using each ability |
| `items` | 4,655 | % of a Pokémon's sets holding each item |
| `moves` | 14,860 | % of a Pokémon's sets running each move |
| `teammates` | 64,565 | % of a Pokémon's teams that include another Pokémon |
| `counters` | 757 | Smogon's checks & counters scores |
| `meta_events` | 79 | Game updates (new Pokémon, Megas, items) with sources |

Tables join on `month` + `pokemon`. `meta_events.stats_name` joins to `usage.pokemon` and `items.item`.

## How to run

```bash
python scripts/build_db.py      # rebuild pokemon_champions.db from data/
python scripts/build_report.py  # rebuild reports/meta_report.xlsx
python scripts/make_chart.py    # rebuild reports/new_megas_trend.png (needs matplotlib)
```

Open `pokemon_champions.db` in [DB Browser for SQLite](https://sqlitebrowser.org/) (or any SQLite client) and run the queries in `sql/`.

## Repository structure

```
data/raw/              monthly Smogon files (YYYY-MM_usage.csv, YYYY-MM_chaos.json)
data/meta_events.csv   game update events with sources
scripts/               build_db.py, build_report.py, make_chart.py
sql/                   analysis queries, one file per question
reports/               Excel report and chart
pokemon_champions.db   built database
```

## Skills

SQL (joins, CTEs, window functions, aggregation, CASE pivots) · Python (data cleaning, JSON → relational tables) · SQLite · Excel (SUMIFS, charts)

## Next

When Smogon publishes December 2026 stats, add Regulation M-D (2 Dec) for a before/after look at newly added items such as Toxic Orb.
