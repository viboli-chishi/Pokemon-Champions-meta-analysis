# Pokémon Champions Meta Analysis (Sep–Nov 2026)

How did the competitive singles meta of **Pokémon Champions** change after the Regulation M-C update, and **why**?

This project uses SQL to analyze 3 months of ladder data (**about 211,000 battles**) from Smogon's public usage statistics. It tracks how players responded when new Pokémon, Mega Evolutions and held items were added to the game.

## Key findings

**1. New Megas spike at launch, then settle.**
Five of the six Megas added in Regulation M-C (9 Sep 2026) peaked in their launch month and then declined. Mega Salamence went from **40.8%** usage in September to **20.0%** in November, but it stayed in the top 5. **Mega Garchomp Z was the only new Mega to grow** (7.5% → 13.6%). It is also one of Mega Salamence's best counters.
→ [`sql/01_new_megas_trend.sql`](sql/01_new_megas_trend.sql)

| Mega | Sep | Oct | Nov |
|---|---|---|---|
| Salamence-Mega | 40.8% | 21.1% | 20.0% |
| Golisopod-Mega | 25.9% | 18.7% | 16.4% |
| Lucario-Mega-Z | 19.1% | 12.3% | 15.3% |
| Garchomp-Mega-Z | 7.5% | 12.8% | 13.6% |
| Baxcalibur-Mega | 7.7% | 3.2% | 4.9% |
| Absol-Mega-Z | 3.1% | 1.7% | 1.9% |

**2. *(in progress)*:** Mega Charizard Y's rise (5.1% → 15.0%) and its pairing with Primarina

**3. *(in progress)*:** Adoption of the 12 new held items added in Regulation M-C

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
python scripts/build_db.py     # rebuilds pokemon_champions.db from data/
```

Then open `pokemon_champions.db` in [DB Browser for SQLite](https://sqlitebrowser.org/) (or any SQLite client) and run the queries in `sql/`.

## Repository structure

```
data/raw/            monthly Smogon files (YYYY-MM_usage.csv, YYYY-MM_chaos.json)
data/meta_events.csv game update events with sources
scripts/build_db.py  builds the database
sql/                 analysis queries, one file per question
reports/             Excel report (coming soon)
pokemon_champions.db built database
```

## Skills

SQL (joins, filtering) · Python (data cleaning, JSON → relational tables) · SQLite
