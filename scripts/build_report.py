"""Build reports/meta_report.xlsx from pokemon_champions.db.

Sheets:
  Usage Data     raw monthly usage (input data for every formula)
  Monthly Report top 20 Pokémon (Sep/Oct/Nov via SUMIFS) + month-over-month change
  New Megas      the 6 Megas added in Reg M-C + line chart
  Item Adoption  ladder-wide share of the 12 new M-C items (from sql/04) + bar chart
  Notes          definitions and sources
"""
import os
import sqlite3

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "pokemon_champions.db")
OUT = os.path.join(ROOT, "reports", "meta_report.xlsx")
MONTHS = ["2026-09", "2026-10", "2026-11"]
LABELS = ["Sep", "Oct", "Nov"]  # text month keys (ISO "2026-09" can be misread as a date by SUMIFS)
LABEL = dict(zip(MONTHS, LABELS))

F = "Arial"
BODY = Font(name=F, size=10)
BOLD = Font(name=F, size=10, bold=True)
HEAD = Font(name=F, size=10, bold=True, color="FFFFFF")
TITLE = Font(name=F, size=14, bold=True)
NOTE = Font(name=F, size=9, italic=True, color="595959")
HFILL = PatternFill("solid", fgColor="1F3864")
THIN = Border(bottom=Side(style="thin", color="BFBFBF"))
PCT = "0.0%"
PTS = '+0.0" pts";-0.0" pts";0.0" pts"'


def header(ws, row, values, col=1):
    for i, v in enumerate(values):
        c = ws.cell(row=row, column=col + i, value=v)
        c.font, c.fill = HEAD, HFILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def tidy_chart(ch):
    ch.roundedCorners = False
    if ch.legend is not None:
        ch.legend.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False


def sumifs(month_label_cell, pokemon_cell):
    # Usage for one Pokémon in one month, pulled from the Usage Data sheet
    return (f"=SUMIFS('Usage Data'!$C:$C,'Usage Data'!$A:$A,{month_label_cell},"
            f"'Usage Data'!$B:$B,{pokemon_cell})")


def main():
    con = sqlite3.connect(DB)
    wb = Workbook()

    # ---------- Usage Data ----------
    ws = wb.active
    ws.title = "Usage Data"
    header(ws, 1, ["Month", "Pokemon", "Usage %", "Rank"])
    rows = con.execute("SELECT month, pokemon, usage_pct/100.0, rank FROM usage ORDER BY month, rank").fetchall()
    for r, (m, p, u, k) in enumerate(rows, start=2):
        ws.cell(r, 1, LABEL[m]).font = BODY
        ws.cell(r, 2, p).font = BODY
        c = ws.cell(r, 3, u); c.font, c.number_format = BODY, "0.000%"
        ws.cell(r, 4, k).font = BODY
    last = len(rows) + 1
    t = Table(displayName="UsageData", ref=f"A1:D{last}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    for col, w in zip("ABCD", (10, 22, 10, 7)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    ws["F1"] = "Source: Smogon usage stats, gen9championsbssregmc, 1630 cutoff (smogon.com/stats). Usage % = weighted share of teams."
    ws["F1"].font = NOTE

    # ---------- Monthly Report ----------
    rp = wb.create_sheet("Monthly Report")
    rp["A1"] = "Pokémon Champions singles: top 20 Pokémon, Sep–Nov 2026"
    rp["A1"].font = TITLE
    rp["A2"] = "All months 2026. Usage pulled from 'Usage Data' with SUMIFS. Ranked by November usage. Change is in percentage points."
    rp["A2"].font = NOTE
    header(rp, 4, ["Pokemon", *LABELS, "Change Oct→Nov", "Change Sep→Nov"])
    rp.row_dimensions[4].height = 30
    top = [p for (p,) in con.execute(
        "SELECT pokemon FROM usage WHERE month='2026-11' ORDER BY rank LIMIT 20")]
    for i, p in enumerate(top):
        r = 5 + i
        rp.cell(r, 1, p).font = BODY
        for j in range(3):
            col = get_column_letter(2 + j)
            c = rp.cell(r, 2 + j, sumifs(f"{col}$4", f"$A{r}"))
            c.font, c.number_format = BODY, PCT
        c = rp.cell(r, 5, f"=(D{r}-C{r})*100"); c.font, c.number_format = BODY, PTS
        c = rp.cell(r, 6, f"=(D{r}-B{r})*100"); c.font, c.number_format = BODY, PTS
        for k in range(1, 7):
            rp.cell(r, k).border = THIN
    # Month headers must equal the month values in Usage Data for SUMIFS to match.
    for j in range(3):
        rp.cell(4, 2 + j).comment = Comment("Header text is used as the SUMIFS month key; must match the Month column in 'Usage Data' (Sep/Oct/Nov).", "report")
    end = 5 + len(top) - 1
    rp.cell(end + 2, 1, "Battles analysed").font = BOLD
    for j, m in enumerate(MONTHS):
        n = con.execute("SELECT battles FROM months WHERE month=?", (m,)).fetchone()[0]
        c = rp.cell(end + 2, 2 + j, n); c.font, c.number_format = BODY, "#,##0"
    rp.cell(end + 3, 1, "Battle counts from Smogon chaos files (info → number of battles).").font = NOTE
    rp.column_dimensions["A"].width = 22
    for col in "BCDEF":
        rp.column_dimensions[col].width = 13
    rp.freeze_panes = "B5"

    # ---------- New Megas ----------
    nm = wb.create_sheet("New Megas")
    nm["A1"] = "The 6 Megas added in Regulation M-C (9 Sep 2026)"
    nm["A1"].font = TITLE
    nm["A2"] = "Five of six peaked in their launch month. Garchomp-Mega-Z was the only one to grow."
    nm["A2"].font = NOTE
    header(nm, 4, ["Pokemon", *LABELS])
    megas = [n for (n,) in con.execute(
        "SELECT stats_name FROM meta_events WHERE event_type='mega_added' AND regulation='M-C'")]
    megas.sort(key=lambda m: -con.execute(
        "SELECT usage_pct FROM usage WHERE month='2026-09' AND pokemon=?", (m,)).fetchone()[0])
    for i, p in enumerate(megas):
        r = 5 + i
        nm.cell(r, 1, p).font = BODY
        for j in range(3):
            col = get_column_letter(2 + j)
            c = nm.cell(r, 2 + j, sumifs(f"{col}$4", f"$A{r}"))
            c.font, c.number_format = BODY, PCT
    mend = 4 + len(megas)
    nm.column_dimensions["A"].width = 20
    for col in "BCD":
        nm.column_dimensions[col].width = 11

    lc = LineChart()
    lc.title = "Usage of the new M-C Megas"
    lc.y_axis.title = "Usage (% of teams)"
    lc.y_axis.number_format = "0%"
    lc.y_axis.majorGridlines = None
    lc.height, lc.width = 9, 17
    # One series per Mega: rows are series, columns are months
    data = Reference(nm, min_col=1, max_col=4, min_row=5, max_row=mend)
    lc.add_data(data, from_rows=True, titles_from_data=True)
    lc.set_categories(Reference(nm, min_col=2, max_col=4, min_row=4))
    for s in lc.series:
        s.smooth = False
        s.marker.symbol = "circle"
    tidy_chart(lc)
    nm.add_chart(lc, "F4")

    # ---------- Item Adoption ----------
    ia = wb.create_sheet("Item Adoption")
    ia["A1"] = "Adoption of the 12 held items added in Regulation M-C"
    ia["A1"].font = TITLE
    ia["A2"] = ("Share of all Pokémon on ladder teams holding the item (usage-weighted). "
                "Values are the output of sql/04_new_item_adoption.sql.")
    ia["A2"].font = NOTE
    header(ia, 4, ["Item", *LABELS])
    q = open(os.path.join(ROOT, "sql", "04_new_item_adoption.sql")).read()
    items = con.execute(q).fetchall()
    for i, (name, s, o, n) in enumerate(items):
        r = 5 + i
        ia.cell(r, 1, name).font = BODY
        for j, v in enumerate((s, o, n)):
            c = ia.cell(r, 2 + j, v / 100.0)
            c.font, c.number_format = Font(name=F, size=10, color="0000FF"), "0.00%"
    iend = 4 + len(items)
    ia.cell(iend + 1, 1, "Blue = values computed in SQL (see sql/04_new_item_adoption.sql), not formulas.").font = NOTE
    ia.column_dimensions["A"].width = 18
    for col in "BCD":
        ia.column_dimensions[col].width = 11

    bc = BarChart()
    bc.type = "bar"
    bc.title = "New items: share of Pokémon holding them (Nov 2026)"
    bc.x_axis.title = None
    bc.y_axis.number_format = "0%"
    bc.y_axis.majorGridlines = None
    bc.height, bc.width = 9, 17
    bc.add_data(Reference(ia, min_col=4, min_row=4, max_row=iend), titles_from_data=True)
    bc.set_categories(Reference(ia, min_col=1, min_row=5, max_row=iend))
    bc.x_axis.scaling.orientation = "maxMin"   # largest at the top
    bc.legend = None
    bc.series[0].graphicalProperties.solidFill = "1F3864"
    tidy_chart(bc)
    ia.add_chart(bc, "F4")

    # ---------- Notes ----------
    nt = wb.create_sheet("Notes")
    notes = [
        ("Data", "Smogon usage statistics, format gen9championsbssregmc (Pokémon Champions singles), 1630 rating cutoff, Sep–Nov 2026. https://www.smogon.com/stats/"),
        ("Usage %", "Share of teams using the Pokémon, weighted toward higher-rated players (Smogon's headline metric). Sums to ~600% per month because each team has 6 Pokémon."),
        ("Change (pts)", "Difference in usage, in percentage points (e.g. 7.6% → 15.0% = +7.4 pts)."),
        ("Item share", "SUM(usage % × % of that Pokémon's sets holding the item) ÷ SUM(usage %) for the month."),
        ("Regulation M-C", "9 Sep – 2 Dec 2026: 23 new Pokémon, 6 new Megas, 12 new held items. Source: Bulbagarden."),
        ("Pivot table", "To explore further: click any cell in 'Usage Data' → Insert → PivotTable; Rows = Pokemon, Columns = Month, Values = Usage %."),
    ]
    nt["A1"] = "Notes"; nt["A1"].font = TITLE
    for i, (k, v) in enumerate(notes, start=3):
        nt.cell(i, 1, k).font = BOLD
        c = nt.cell(i, 2, v); c.font = BODY; c.alignment = Alignment(wrap_text=True, vertical="top")
        nt.cell(i, 1).alignment = Alignment(vertical="top")
    nt.column_dimensions["A"].width = 16
    nt.column_dimensions["B"].width = 100

    wb.move_sheet("Monthly Report", offset=-1)
    wb.active = 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
