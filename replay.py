"""Regenerate the reproduced values of Hu & Meng (Sci Rep 2026) and compare every cell.

One NumPy legacy stream, seeded once with 42, drawn in this order (0-based standard-normal
positions):
     0-1151  not found in any published table (drawn and discarded here)
  1152-1199  Table S10 system load: per hour, active N(100, 10) then reactive N(30, 5)
  1200-1487  Table S4 GIS temperature: 96 rows x 3 locations, N(30, 1)
  1488-1655  not found in any published table (drawn and discarded here)
  1656-1727  Table S6 SF6 gas density, N(6.2, 0.05)
  1728-1799  Table S7 SF6 gas pressure, N(0.55, 0.01)
  1800-2015  Table S8 SF6 gas temperature: 72 rows x 3 locations, N(25, 0.5)
Article Tables 3, 4 and 5 (active power) repeat hourly rows of S8, S4 and S10.

A cell counts as reproduced when the published text equals the generated value rounded to the
same number of decimals (most cells print the full double, and are then identical).
Writes compare.csv; exits non-zero if any cell is not reproduced.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# ---- generate ------------------------------------------------------------------------------
rs = np.random.RandomState(42)                      # = np.random.seed(42)
rs.normal(0, 1, 1152)                               # draws 0-1151: not in any published table
active = np.empty(24)
reactive = np.empty(24)
for hour in range(24):                              # Table S10, draws 1152-1199
    active[hour] = rs.normal(100, 10)
    reactive[hour] = rs.normal(30, 5)
gis_temp = rs.normal(30, 1, size=(96, 3))           # Table S4, draws 1200-1487
rs.normal(0, 1, 168)                                # draws 1488-1655: not in any published table
density = rs.normal(6.2, 0.05, 72)                  # Table S6, draws 1656-1727
pressure = rs.normal(0.55, 0.01, 72)                # Table S7, draws 1728-1799
sf6_temp = rs.normal(25, 0.5, size=(72, 3))         # Table S8, draws 1800-2015


def position(table, row, col):
    """0-based stream position of a generated cell (row 1-based, col 0-based)."""
    i = row - 1
    if table == "S10":
        return 1152 + 2 * i + col
    if table == "S4":
        return 1200 + 3 * i + col
    if table == "S6":
        return 1656 + i
    if table == "S7":
        return 1728 + i
    if table == "S8":
        return 1800 + 3 * i + col
    raise KeyError(table)


# ---- published cells and the generated value each one is compared with ----------------------
def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


cells = []   # (table, row, time, column, published text, generated float, stream position)

for name, table, gen, first in [
        ("table_s4_gis_temperature.csv", "S4", gis_temp, 2),
        ("table_s6_sf6_density.csv", "S6", density[:, None], 2),
        ("table_s7_sf6_pressure.csv", "S7", pressure[:, None], 2),
        ("table_s8_sf6_temperature.csv", "S8", sf6_temp, 2),
        ("table_s10_system_load.csv", "S10", np.column_stack([active, reactive]), 2)]:
    head, rows = read(name)
    for r in rows:
        row = int(r[0])
        for j in range(gen.shape[1]):
            cells.append((f"Table {table}", row, r[1], head[first + j], r[first + j],
                          float(gen[row - 1, j]), position(table, row, j)))

head, rows = read("article_tables_2_to_5.csv")
for table, row, time, column, text in rows:
    hour = int(row) - 1
    if table == "Table 3" and column.startswith("Loc.1 SF6"):          # = S8 location 1, hourly rows
        g, pos = sf6_temp[3 * hour, 0], position("S8", 3 * hour + 1, 0)
    elif table == "Table 3":                                            # = S4 key location 1, hourly rows
        g, pos = gis_temp[4 * hour, 0], position("S4", 4 * hour + 1, 0)
    elif table == "Table 4":                                            # = S4, hourly rows
        k = int(column.split("[column ")[1].rstrip("]")) - 1
        g, pos = gis_temp[4 * hour, k], position("S4", 4 * hour + 1, k)
    elif table == "Table 5" and column.startswith("Active"):            # = S10 active load
        g, pos = active[hour], position("S10", hour + 1, 0)
    else:
        continue          # Table 2 and Table 5 leakage current: not reproduced (README, Not explained)
    cells.append((table, int(row), time, column, text, float(g), pos))


# ---- compare --------------------------------------------------------------------------------
def reproduced(text, gen):
    decimals = len(text.split(".")[1]) if "." in text else 0
    return float(text) == gen or f"{gen:.{decimals}f}" == f"{float(text):.{decimals}f}"


out, tally, bad = [], {}, []
for table, row, time, column, text, gen, pos in cells:
    ok = reproduced(text, gen)
    d = float(text) - gen
    out.append({"table": table, "row": row, "time": time, "column": column, "stream_position": pos,
                "published": text, "generated": repr(gen), "diff": "0" if d == 0 else f"{d:.2e}"})
    t = tally.setdefault(table, [0, 0, 0])
    t[0] += ok
    t[1] += 1
    t[2] += float(text) == gen
    if not ok:
        bad.append((table, row, column, text, gen))

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for table, (k, n, exact) in tally.items():
    print(f"{table:9s} {k:4d} of {n:4d} cells reproduced ({exact} identical to the full double, "
          f"{k - exact} equal at the printed precision)")
for b in bad:
    print("NOT REPRODUCED:", b)
ok = sum(t[0] for t in tally.values())
n = sum(t[1] for t in tally.values())
print(f"{ok} of {n} published cells reproduced by np.random.seed(42) normal draws (positions 1152-2015).")
sys.exit(0 if ok == n else 1)
