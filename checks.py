"""Consistency checks that need no random-number generator.

Reads only the transcribed CSV files in this repository and prints numbered observations.
"""

import csv
import re
import statistics as st
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def sig_digits(text):
    return len(re.sub(r"^0+", "", text.replace(".", "").replace("-", "")))


def when(text):
    text = text.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M", "%Y/%m/%d %H:%M:%S"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    raise ValueError(text)


S = {}
for key, name in [("S1", "table_s1_leak_comparison.csv"), ("S4", "table_s4_gis_temperature.csv"),
                  ("S6", "table_s6_sf6_density.csv"), ("S7", "table_s7_sf6_pressure.csv"),
                  ("S8", "table_s8_sf6_temperature.csv"), ("S9", "table_s9_leakage_current.csv"),
                  ("S10", "table_s10_system_load.csv")]:
    S[key] = read(name)
_, art = read("article_tables_2_to_5.csv")


def col(key, j):
    return [r[j] for r in S[key][1]]


def num(key, j):
    return [float(x) for x in col(key, j)]


n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


# 1. printed precision
obs("Printed precision of the numeric cells (significant digits), per table:")
for key, first in [("S1", 3), ("S4", 2), ("S6", 2), ("S7", 2), ("S8", 2), ("S9", 3), ("S10", 2)]:
    head, rows = S[key]
    texts = [r[j] for r in rows for j in range(first, len(head))]
    full = sum(sig_digits(t) >= 15 for t in texts)
    short = sum(sig_digits(t) <= 10 for t in texts)
    print(f"   Table {key:3s}: {len(texts):3d} cells; {full:3d} with 15-17 significant digits, "
          f"{short:3d} with 10 or fewer")
texts = [r[4] for r in art if r[0] in ("Table 3", "Table 4", "Table 5")]
print(f"   Article Tables 3-5: {len(texts)} cells; {sum(sig_digits(t) >= 15 for t in texts)} with 15-17 "
      f"significant digits")
texts = [r[4] for r in art if r[0] == "Table 2"]
print(f"   Article Table 2: {len(texts)} cells; {sum(sig_digits(t) <= 10 for t in texts)} with 10 or fewer")

# 2. article tables repeat supplementary rows
obs("The article's Tables 2-5 repeat rows of the supplementary tables:")
s1 = S["S1"][1]
t2 = [r for r in art if r[0] == "Table 2"]
same = all(r[4] == s1[int(r[1]) - 1][3 + ["SF6 gas density/(kg/m³)", "SF6 Gas Pressure/(MPa)",
                                          "Key Loc. 1 Temp./(℃)"].index(r[3])] for r in t2)
print(f"   Table 2 ({len(t2)} cells) = Table S1 rows 1-6 (density, pressure, temperature location 1), "
      f"cell text identical: {same}")
s8 = S["S8"][1]
s4 = S["S4"][1]
t3 = [r for r in art if r[0] == "Table 3"]
ok_sf6 = all(when(s8[3 * (int(r[1]) - 1)][1]) == when(r[2]) and
             float(f"{float(r[4]):.10g}") == float(s8[3 * (int(r[1]) - 1)][2])
             for r in t3 if r[3].startswith("Loc.1"))
ok_gis = all(r[4] == s4[4 * (int(r[1]) - 1)][2] for r in t3 if r[3].startswith("Key"))
print(f"   Table 3 SF6 gas temperature (4 cells) = Table S8 location 1 at 00:00, 01:00, 02:00, 03:00 "
      f"(rows 1, 4, 7, 10), S8 printing 10 significant digits of the article's 17: {ok_sf6}")
print(f"   Table 3 'Key Loc. 1 Temp.' (4 cells) = Table S4 key location 1 at the same hours "
      f"(rows 1, 5, 9, 13), cell text identical: {ok_gis}")
t4 = [r for r in art if r[0] == "Table 4"]
ok4 = all(r[4] == s4[4 * (int(r[1]) - 1)][1 + int(r[3].split("[column ")[1].rstrip("]"))] for r in t4)
print(f"   Table 4 ({len(t4)} cells) = Table S4 key locations 1, 2, 3 at the same hours, cell text "
      f"identical: {ok4}. All three Table 4 columns are headed 'Key Loc. 1 Temp./(℃)'.")
s10 = S["S10"][1]
s9 = S["S9"][1]
t5 = [r for r in art if r[0] == "Table 5"]
ok5a = all(float(f"{float(r[4]):.10g}") == float(s10[int(r[1]) - 1][2]) for r in t5 if r[3].startswith("Active"))
ok5b = all(r[4] == s9[int(r[1]) - 1][3] for r in t5 if r[3].startswith("Average"))
print(f"   Table 5 active power (5 cells) = Table S10 active load, hours 00-04, S10 printing 10 "
      f"significant digits of the article's 16-17: {ok5a}")
print(f"   Table 5 average leakage current (5 cells) = Table S9 average leakage current, hours "
      f"00-04, cell text identical: {ok5b}")

# 3. time grids
obs("Time grids of the supplementary tables:")
for key, label in [("S4", "Table S4"), ("S6", "Table S6"), ("S7", "Table S7"), ("S8", "Table S8"),
                   ("S9", "Table S9"), ("S1", "Table S1")]:
    j = 2 if key == "S1" else 1
    t = [when(x) for x in col(key, j)]
    steps = {int((b - a).total_seconds() // 60) for a, b in zip(t, t[1:])}
    print(f"   {label}: {len(t)} rows, {t[0]:%Y-%m-%d %H:%M} to {t[-1]:%Y-%m-%d %H:%M}, "
          f"step(s) {sorted(steps)} min")
print(f"   Table S10: {len(s10)} hourly rows, '{s10[0][1]}' to '{s10[-1][1]}'")

# 4. summary statistics of the reproduced series
obs("Mean and SD of each reproduced series (sample SD):")
for key, j, label in [("S6", 2, "S6 SF6 gas density (kg/m3)"), ("S7", 2, "S7 SF6 gas pressure (MPa)"),
                      ("S8", 2, "S8 temperature location 1 (°C)"), ("S8", 3, "S8 temperature location 2 (°C)"),
                      ("S8", 4, "S8 temperature location 3 (°C)"), ("S4", 2, "S4 key location 1 (°C)"),
                      ("S4", 3, "S4 key location 2 (°C)"), ("S4", 4, "S4 key location 3 (°C)"),
                      ("S10", 2, "S10 active load (MW)"), ("S10", 3, "S10 reactive load (Mvar)")]:
    v = num(key, j)
    print(f"   {label:34s} n={len(v):3d}  mean {st.mean(v):9.4f}  SD {st.stdev(v):8.4f}  "
          f"min {min(v):9.4f}  max {max(v):9.4f}")

# 5. the text's round numbers against the series
obs("The paper's round numbers next to the series:")
d, p = num("S6", 2), num("S7", 2)
print("   'Normal operation' (Data-driven equipment condition assessment logic): \"The SF6 gas density "
      "stays within 6.2 ± 0.1 kg/m³, with pressure maintained at 0.55 ± 0.01 MPa.\"")
print(f"   Table S6: {sum(abs(x - 6.2) <= 0.1 for x in d)} of {len(d)} densities within 6.2 ± 0.1; "
      f"Table S7: {sum(abs(x - 0.55) <= 0.01 for x in p)} of {len(p)} pressures within 0.55 ± 0.01")
print("   Leak paragraph (Table 2): \"the gas density decreased from 6.2 kg/m³ to 6.1 kg/m³, while the pressure "
      "dropped from 0.55 MPa to 0.54 MPa\" and temperature declined \"from 25 °C to 24.8–24.9 °C\".")
r = [x for x in art if x[0] == "Table 2"]
for c in ("SF6 gas density/(kg/m³)", "SF6 Gas Pressure/(MPa)", "Key Loc. 1 Temp./(℃)"):
    print(f"   Table 2 {c}: " + ", ".join(x[4] for x in r if x[3] == c))
print("   Leakage-current paragraph (Table 3): \"when arrester leakage current exceeds 25 mA, the adjacent "
      "SF6 gas temperature rises from 25 °C to 26 °C ... from 30 °C to 31–32 °C\".")
lc = num("S9", 3)
print(f"   Table S9 average leakage current: {sum(x > 25 for x in lc)} of {len(lc)} hours above 25 mA "
      f"(range {min(lc):.3f}-{max(lc):.3f} mA)")
print("   Normal operation: \"The leakage current of surge arresters is less than 20 mA\"; "
      f"Table S9: {sum(x >= 20 for x in lc)} of {len(lc)} hourly averages are 20 mA or more")
g = [float(x) for j in (2, 3, 4) for x in col("S4", j)]
print(f"   Normal operation: \"The GIS equipment temperature remains below 35 °C\"; Table S4 maximum "
      f"{max(g):.3f} °C")

# 6. Table S9 internal order
obs("Table S9 (surge arrester leakage current), row by row:")
mean, mx, mn = num("S9", 3), num("S9", 4), num("S9", 5)
print(f"   'Maximum' below 'Average' in {sum(a < b for a, b in zip(mx, mean))} of {len(mean)} rows")
print(f"   'Minimum' above 'Average' in {sum(a > b for a, b in zip(mn, mean))} of {len(mean)} rows")
print(f"   'Minimum' above 'Maximum' in {sum(a > b for a, b in zip(mn, mx))} of {len(mean)} rows")
print(f"   'Voltage level' values: {sorted(set(col('S9', 2)))}")
unc = num("S9", 6)
print(f"   'Uncertainty': {min(unc):.4f}-{max(unc):.4f} mA")
print("   Methods: leakage current is measured \"covering a range from 100µA to 100 mA, with an "
      "uncertainty of ≤ 0.5%\"")
