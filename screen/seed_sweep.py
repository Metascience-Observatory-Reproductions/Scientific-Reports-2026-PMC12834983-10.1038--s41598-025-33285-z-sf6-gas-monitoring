"""Search NumPy legacy RandomState seeds for the columns that replay.py does not reproduce.

For every seed in [first, last), both random_sample() (uniform) and standard_normal() streams
(first 6,000 draws), and strides 1-5 (a column taken from a size=(n, k) array with k = stride),
it asks whether the first four values of a column equal a + b * draw at four consecutive
positions, for any a and b (relative tolerance 1e-6). The columns are Table S1's five and
Table S9's four numeric columns. Table S10 active load and Table S4 key location 1 are included
as controls: they must be found at seed 42.

    python screen/seed_sweep.py 0 10001      (about 20 minutes on one core)

Prints one line per match, then a summary line.
"""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def column(name, j, n=4):
    with open(ROOT / name, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0][j], np.array([float(r[j]) for r in rows[1:1 + n]])


targets = {}
for j in range(3, 8):
    targets[("S1",) + (column("table_s1_leak_comparison.csv", j)[0],)] = column("table_s1_leak_comparison.csv", j)[1]
for j in range(3, 7):
    targets[("S9",) + (column("table_s9_leakage_current.csv", j)[0],)] = column("table_s9_leakage_current.csv", j)[1]
targets[("control S10",) + (column("table_s10_system_load.csv", 2)[0],)] = column("table_s10_system_load.csv", 2)[1]
targets[("control S4",) + (column("table_s4_gis_temperature.csv", 2)[0],)] = column("table_s4_gis_temperature.csv", 2)[1]

L = 6000
first, last = int(sys.argv[1]), int(sys.argv[2])
hits = 0
for seed in range(first, last):
    for kind in ("normal", "uniform"):
        rs = np.random.RandomState(seed)
        z = rs.standard_normal(L) if kind == "normal" else rs.random_sample(L)
        for s in range(1, 6):
            z0, z1, z2, z3 = z[:L - 3 * s], z[s:L - 2 * s], z[2 * s:L - s], z[3 * s:]
            with np.errstate(all="ignore"):
                rz = (z1 - z0) / (z2 - z0)
            for key, v in targets.items():
                r = (v[1] - v[0]) / (v[2] - v[0])
                for o in np.nonzero(np.abs(rz - r) < 1e-6 * max(1, abs(r)))[0]:
                    b = (v[1] - v[0]) / (z1[o] - z0[o])
                    a = v[0] - b * z0[o]
                    if abs(a + b * z3[o] - v[3]) < 1e-6 * abs(v[3]):
                        hits += 1
                        print(f"seed {seed} {kind} stride {s} position {o}: {key[0]} '{key[1]}' "
                              f"= {a:.6g} + {b:.6g} * draw", flush=True)
print(f"seeds {first}-{last - 1}: {hits} matches")
