"""Draw reports/new_megas_trend.png for the README (usage of the 6 new M-C Megas)."""
import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(ROOT, "pokemon_champions.db"))
rows = con.execute("""
    SELECT u.pokemon, u.month, u.usage_pct
    FROM meta_events m JOIN usage u ON m.stats_name = u.pokemon
    WHERE m.event_type = 'mega_added' ORDER BY u.pokemon, u.month""").fetchall()
data = {}
for p, m, v in rows:
    data.setdefault(p, []).append(v)

HIGHLIGHT = {"Salamence-Mega": "#f47230", "Garchomp-Mega-Z": "#257de0"}
MUTED, INK, INK2, GRID = "#c4c4c4", "#1a1a1a", "#666666", "#e7e7e7"
x = [0, 1, 2]

fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
# muted lines first so highlighted ones draw on top
for p in sorted(data, key=lambda k: k in HIGHLIGHT):
    c = HIGHLIGHT.get(p, MUTED)
    ax.plot(x, data[p], color=c, lw=2, marker="o", ms=5,
            markeredgecolor="white", markeredgewidth=1.2, zorder=3 if p in HIGHLIGHT else 2)

# direct labels at line ends, nudged apart so they don't collide
ends = sorted(((v[-1], p) for p, v in data.items()), reverse=True)
placed, gap = [], 1.5
for v, p in ends:
    y = v if not placed or placed[-1] - v >= gap else placed[-1] - gap
    placed.append(y)
    ax.annotate(f"{p}  {v:.1f}%", (2, v), xytext=(2.08, y), textcoords="data",
                va="center", fontsize=8.5, color=INK,
                fontweight="bold" if p in HIGHLIGHT else "normal")
ax.annotate("40.8%", (0, data["Salamence-Mega"][0]), xytext=(6, 0), textcoords="offset points",
            va="center", fontsize=8.5, color=INK)

ax.set_xticks(x, ["Sep 2026\n(launch)", "Oct 2026", "Nov 2026"], color=INK2, fontsize=9)
ax.set_xlim(-0.15, 2.9)
ax.set_ylim(0, 45)
ax.set_yticks(range(0, 46, 10), [f"{t}%" for t in range(0, 46, 10)], color=INK2, fontsize=9)
ax.set_ylabel("Usage (% of teams)", color=INK2, fontsize=9)
ax.grid(axis="y", color=GRID, lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.tick_params(length=0)
ax.set_title("New Megas spike at launch, then settle. Only Mega Garchomp Z grew.",
             loc="left", fontsize=11, color=INK, fontweight="bold", pad=12)
fig.text(0.01, 0.01, "Source: Smogon usage stats, Pokémon Champions singles (Reg M-C), 1630 cutoff",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
out = os.path.join(ROOT, "reports", "new_megas_trend.png")
fig.savefig(out, facecolor="white")
print("saved", out)
