# Reproducing data in "Development and practical application of condition monitoring system for ultra-high voltage electrical equipment" with a random number generator

**Summary**

- **721 published cells** are reproduced by NumPy's legacy generator seeded with 42, drawing
  normal values in one run. They are all 696 values of supplementary Tables S4, S6, S7, S8 and
  S10 (GIS temperature, SF6 gas density, pressure and temperature, system load) and 25 cells of
  the article's Tables 3, 4 and 5.
- Each series is `np.random.normal(mean, sd)` with round parameters: density 6.2 ± 0.05 kg/m³,
  pressure 0.55 ± 0.01 MPa, SF6 temperature 25 ± 0.5 °C, GIS temperature 30 ± 1 °C, active load
  100 ± 10 MW, reactive load 30 ± 5 Mvar. Most cells print the generator's double to 15–17 digits.
- The paper presents the series as monitoring data: "All graphical data presented in this study
  are derived from real-time measurements, with analytical datasets being directly acquired from
  the monitoring instrumentation." It names the gas density relay and temperature sensor used.
- The round numbers the text gives for normal operation and before the leak (6.2 kg/m³, 0.55 MPa,
  25 °C, 30 °C) are these parameters.
- Supplementary Tables S1 (leak event) and S9 (surge arrester leakage current), and the article
  cells that repeat them, are not reproduced.

**Paper.** Shuxin Hu, Ming Meng. "Development and practical application of condition monitoring
system for ultra-high voltage electrical equipment." *Scientific Reports* 2026; 16: 3314.
[doi:10.1038/s41598-025-33285-z](https://doi.org/10.1038/s41598-025-33285-z) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC12834983).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The supplementary material is one archive,
   `41598_2025_33285_MOESM1_ESM.zip` ("Supplementary Material 1" on the
   [article page](https://doi.org/10.1038/s41598-025-33285-z); PMC Open Access copy:
   <https://pmc-oa-opendata.s3.amazonaws.com/PMC12834983.1/41598_2025_33285_MOESM1_ESM.zip>).
   Inside its folder `Supplementary experimental data` are 11 CSV files. The reproduced ones are:
   - `Table S4 GIS device temperature data.csv`: columns 2–4, all 96 rows;
   - `Table S6 SF6 gas density data.csv`: column 2, all 72 rows;
   - `Table S7 SF6 gas pressure data.csv`: column 2, all 72 rows;
   - `Table S8 SF6 gas temperature data.csv`: columns 2–4, all 72 rows;
   - `Table S10 System load data.csv`: columns 2–3, all 24 rows.

   In each file the header line lost its line ending, so the first data row sits on the header's
   line. The article's Tables 3, 4 and 5 (active power column) are in the article itself (DOI
   link above). The `table_s*.csv` files in this repository transcribe the supplementary files
   (row 1 = first data row, English column names with the Chinese header), and
   `article_tables_2_to_5.csv` transcribes the article's Tables 2–5.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Scientific-Reports-2026-PMC12834983-10.1038--s41598-025-33285-z-sf6-gas-monitoring.git
   cd Scientific-Reports-2026-PMC12834983-10.1038--s41598-025-33285-z-sf6-gas-monitoring
   ```
3. **Install.** Python 3 and NumPy. The replay uses NumPy's legacy `RandomState`, whose stream
   has not changed between NumPy versions.
   ```
   pip install -r requirements.txt
   ```
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Table S4   288 of  288 cells reproduced (275 identical to the full double, 13 equal at the printed precision)
   Table S6    72 of   72 cells reproduced (67 identical to the full double, 5 equal at the printed precision)
   Table S7    72 of   72 cells reproduced (66 identical to the full double, 6 equal at the printed precision)
   Table S8   216 of  216 cells reproduced (0 identical to the full double, 216 equal at the printed precision)
   Table S10   48 of   48 cells reproduced (0 identical to the full double, 48 equal at the printed precision)
   Table 3      8 of    8 cells reproduced (8 identical to the full double, 0 equal at the printed precision)
   Table 4     12 of   12 cells reproduced (12 identical to the full double, 0 equal at the printed precision)
   Table 5      5 of    5 cells reproduced (5 identical to the full double, 0 equal at the printed precision)
   721 of 721 published cells reproduced by np.random.seed(42) normal draws (positions 1152-2015).
   ```
   Success is the last line `721 of 721 ...` and exit status 0. It writes `compare.csv` with the
   published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   z = np.random.normal(0, 1, 1800)        # the first 1,800 standard-normal draws
   print(100 + 10 * z[1152])               # Table S10 row 1, active load
   print(30 + 1 * z[1200])                 # Table S4 row 1, key location 1
   print(6.2 + 0.05 * z[1656])             # Table S6 row 1, SF6 gas density
   print(0.55 + 0.01 * z[1728])            # Table S7 row 1, SF6 gas pressure
   ```
   It prints `93.61038252310497`, `30.125224502647907`, `6.208423048813481` and
   `0.5536728731340135`. The published cells:

   | printed | published cell |
   |---|---|
   | 93.61038252310497 | article Table 5, 2024/1/1 0:00:00, Active Power Load/(MW): `93.61038252310497`; Table S10 row 1, active load: `93.61038252` |
   | 30.125224502647907 | Table S4 row 1 (2024-01-01 00:00:00), key location 1; article Tables 3 and 4, first row |
   | 6.208423048813481 | Table S6 row 1 (2024-01-01 00:00:00), SF6 gas density |
   | 0.5536728731340135 | Table S7 row 1 (2024-01-01 00:00:00), SF6 gas pressure |

## Dataset

The supplementary archive is introduced only as "Supplementary Material 1" ("Below is the link to
the electronic supplementary material."). Its files are titled as tables of monitoring data,
with timestamps on 2024-01-01: S4 every 15 minutes, S6–S8 every 20 minutes, S10 hourly.

What the paper says about these quantities:

- Test results and analysis: "All graphical data presented in this study are derived from
  real-time measurements, with analytical datasets being directly acquired from the monitoring
  instrumentation."
- SF6 gas parameters section: "SF6 gas density is measured using a gas density relay, with a
  detection range of 0 to 10.00 kg/m3 and a measurement uncertainty of ≤ 5%. SF6 gas pressure is
  measured using a gas density relay, with a detection range of 0 to 1.00 MPa" and "SF6 gas
  temperature is measured using a temperature sensor".
- Number of discharge occurrences section: "Measure active power, with an accuracy of Class 0.5.
  Measure reactive power, with an accuracy of Class 1.0."
- Data availability: "The datasets used and/or analysed during the current study are available
  from the corresponding author on reasonable request."
- Author contributions: "S.H. conceived and designed the study, performed data collection and
  statistical analysis".

The article's Table 3 ("Time-dependent variations in SF6 gas and GIS equipment temperatures"),
Table 4 ("GIS equipment temperature distribution") and Table 5 ("Active power and leakage current
at different time intervals") print the first hourly rows of these series.

In the body text, "simulat" appears only for a calibration chamber ("The chamber method
simulates different temperatures") and a leak condition of Fig. 3 ("Simulated leakage
demonstrates a clear density decline (5.791 kg/m³)"), and "random" only in "Random Forest". No
sentence says that any table or supplementary file was generated, and no code is
linked.

## Finding

```python
import numpy as np

np.random.seed(42)                                  # one seed for everything below

# Draws 0-1151: not found in any published table or supplementary file
not_found_1 = np.random.normal(0, 1, 1152)

# Table S10 "System load data": 24 hourly rows, active load (MW) then reactive load (Mvar)
active_load = []
reactive_load = []
for hour in range(24):
    active_load.append(np.random.normal(100, 10))  # mean 100 MW, SD 10
    reactive_load.append(np.random.normal(30, 5))  # mean 30 Mvar, SD 5

# Table S4 "GIS device temperature data": 96 rows (every 15 min), key locations 1, 2, 3 (°C)
gis_temperature = np.random.normal(30, 1, size=(96, 3))

# Draws 1488-1655: not found in any published table or supplementary file
not_found_2 = np.random.normal(0, 1, 168)

# Table S6 "SF6 gas density data": 72 rows (every 20 min), kg/m³
sf6_density = np.random.normal(6.2, 0.05, 72)

# Table S7 "SF6 gas pressure data": 72 rows (every 20 min), MPa
sf6_pressure = np.random.normal(0.55, 0.01, 72)

# Table S8 "SF6 gas temperature data": 72 rows (every 20 min), temperature locations 1, 2, 3 (°C)
sf6_temperature = np.random.normal(25, 0.5, size=(72, 3))

# Article Tables 3, 4 and 5 print the first hourly rows of the same arrays
table3_sf6_temperature = sf6_temperature[0:12:3, 0]  # 00:00, 01:00, 02:00, 03:00 (S8 rows 1, 4, 7, 10)
table3_key_location_1 = gis_temperature[0:16:4, 0]   # same hours (S4 rows 1, 5, 9, 13)
table4_key_locations = gis_temperature[0:16:4, :]    # same hours, all three locations
table5_active_power = active_load[0:5]               # 00:00 to 04:00

for name, values in [("Table S10 active load", active_load), ("Table S10 reactive load", reactive_load),
                     ("Table S4", gis_temperature.tolist()), ("Table S6", sf6_density.tolist()),
                     ("Table S7", sf6_pressure.tolist()), ("Table S8", sf6_temperature.tolist()),
                     ("Table 3 SF6 gas temperature", table3_sf6_temperature.tolist()),
                     ("Table 3 key location 1", table3_key_location_1.tolist()),
                     ("Table 4", table4_key_locations.tolist()), ("Table 5 active power", table5_active_power)]:
    print(name, values)
```

- **Distributions.** Every reproduced series is normal with a round mean and SD (Summary). A
  two-dimensional draw such as `size=(96, 3)` fills row by row, so the three locations of one
  timestamp are consecutive draws; S10 alternates active and reactive load the same way.
- **Stream positions.** One run takes draws 1152–2015 in the order S10, S4, S6, S7, S8. Two
  stretches in between (draws 0–1151 and 1488–1655) match no published value (see *Not
  explained*); the program above draws and discards them so the later positions line up.
- **Printed precision.** 408 of the 696 supplementary cells print the full double (15–17
  significant digits); the other 288 print 10 significant digits: all of S8 and S10, and 24
  scattered cells of S4, S6 and S7. Every one equals the generated value at its printed
  precision. The article's Tables 3–5 print all 25 cells at full precision, including the S8 and
  S10 values that the supplementary file gives to 10 digits.
- **No derived columns.** Every reproduced cell is a single draw. The article tables are rows of
  the supplementary series, not summaries.
- The paper does not say these values were simulated.

Running and checking it: see *How to reproduce*.

## Published vs generated values

First and last row of each block (built from `compare.csv`, which has all 721 cells; the article
tables print at most four or five hourly rows):

| Table | Row | Time | Column | Stream position | Published | Generated, rounded as printed |
|---|---|---|---|---|---|---|
| Table S4 | 1 | 2024-01-01 00:00:00 | Key location 1 temperature (°C) (关键部位1温度) | 1200 | 30.125224502647907 | 30.125224502647907 |
| Table S4 | 1 | 2024-01-01 00:00:00 | Key location 2 temperature (°C) (关键部位2温度) | 1201 | 29.570594458874748 | 29.570594458874748 |
| Table S4 | 1 | 2024-01-01 00:00:00 | Key location 3 temperature (°C) (关键部位3温度) | 1202 | 30.122297503032282 | 30.122297503032282 |
| Table S4 | 96 | 2024/1/1 23:45 | Key location 1 temperature (°C) (关键部位1温度) | 1485 | 30.93259083187309 | 30.93259083187309 |
| Table S4 | 96 | 2024/1/1 23:45 | Key location 2 temperature (°C) (关键部位2温度) | 1486 | 28.581634267066967 | 28.581634267066967 |
| Table S4 | 96 | 2024/1/1 23:45 | Key location 3 temperature (°C) (关键部位3温度) | 1487 | 28.239191188019223 | 28.239191188019223 |
| Table S6 | 1 | 2024-01-01 00:00:00 | SF6 gas density (kg/m3) (SF6气体密度) | 1656 | 6.208423048813481 | 6.208423048813481 |
| Table S6 | 72 | 2024/1/1 23:40 | SF6 gas density (kg/m3) (SF6气体密度) | 1727 | 6.240402889914058 | 6.240402889914058 |
| Table S7 | 1 | 2024-01-01 00:00:00 | SF6 gas pressure (MPa) (SF6气体压力) | 1728 | 0.5536728731340135 | 0.5536728731340135 |
| Table S7 | 72 | 2024/1/1 23:40 | SF6 gas pressure (MPa) (SF6气体压力) | 1799 | 0.5502131164867194 | 0.5502131164867194 |
| Table S8 | 1 | 2024-01-01 00:00:00 | Temperature location 1 (°C) (温度位置1) | 1800 | 25.95059534 | 25.95059534 |
| Table S8 | 1 | 2024-01-01 00:00:00 | Temperature location 2 (°C) (温度位置2) | 1801 | 24.96966959 | 24.96966959 |
| Table S8 | 1 | 2024-01-01 00:00:00 | Temperature location 3 (°C) (温度位置3) | 1802 | 24.64579662 | 24.64579662 |
| Table S8 | 72 | 2024/1/1 23:40 | Temperature location 1 (°C) (温度位置1) | 2013 | 24.53004845 | 24.53004845 |
| Table S8 | 72 | 2024/1/1 23:40 | Temperature location 2 (°C) (温度位置2) | 2014 | 25.41473742 | 25.41473742 |
| Table S8 | 72 | 2024/1/1 23:40 | Temperature location 3 (°C) (温度位置3) | 2015 | 24.90308693 | 24.90308693 |
| Table S10 | 1 | 2024-01-01 00:00 - 2024-01-01 01:00 | Active load (MW) (有功负荷) | 1152 | 93.61038252 | 93.61038252 |
| Table S10 | 1 | 2024-01-01 00:00 - 2024-01-01 01:00 | Reactive load (Mvar) (无功负荷) | 1153 | 23.38455103 | 23.38455103 |
| Table S10 | 24 | 2024-01-01 23:00 - 2024-01-02 00:00 | Active load (MW) (有功负荷) | 1198 | 102.2391413 | 102.2391413 |
| Table S10 | 24 | 2024-01-01 23:00 - 2024-01-02 00:00 | Reactive load (Mvar) (无功负荷) | 1199 | 36.82070215 | 36.82070215 |
| Table 3 | 1 | 2024/1/1 0:00:00 | Loc.1 SF6 Gas Temperature at/(°C) | 1800 | 25.950595342876504 | 25.950595342876504 |
| Table 3 | 1 | 2024/1/1 0:00:00 | Key Loc. 1 Temp./(℃) | 1200 | 30.125224502647907 | 30.125224502647907 |
| Table 3 | 4 | 2024/1/1 3:00:00 | Loc.1 SF6 Gas Temperature at/(°C) | 1827 | 25.705466189873135 | 25.705466189873135 |
| Table 3 | 4 | 2024/1/1 3:00:00 | Key Loc. 1 Temp./(℃) | 1236 | 31.67770081407644 | 31.67770081407644 |
| Table 4 | 1 | 2024/1/1 0:00:00 | Key Loc. 1 Temp./(℃) [column 1] | 1200 | 30.125224502647907 | 30.125224502647907 |
| Table 4 | 1 | 2024/1/1 0:00:00 | Key Loc. 1 Temp./(℃) [column 2] | 1201 | 29.570594458874748 | 29.570594458874748 |
| Table 4 | 1 | 2024/1/1 0:00:00 | Key Loc. 1 Temp./(℃) [column 3] | 1202 | 30.122297503032282 | 30.122297503032282 |
| Table 4 | 4 | 2024/1/1 3:00:00 | Key Loc. 1 Temp./(℃) [column 1] | 1236 | 31.67770081407644 | 31.67770081407644 |
| Table 4 | 4 | 2024/1/1 3:00:00 | Key Loc. 1 Temp./(℃) [column 2] | 1237 | 29.446411758292005 | 29.446411758292005 |
| Table 4 | 4 | 2024/1/1 3:00:00 | Key Loc. 1 Temp./(℃) [column 3] | 1238 | 30.568983079185276 | 30.568983079185276 |
| Table 5 | 1 | 2024/1/1 0:00:00 | Active Power Load/(MW) | 1152 | 93.61038252310497 | 93.61038252310497 |
| Table 5 | 5 | 2024/1/1 4:00:00 | Active Power Load/(MW) | 1160 | 75.00594285126427 | 75.00594285126427 |

## Supporting observations (`python checks.py`)

1. **Printed precision.** S4, S6 and S7 print 15–17 significant digits in 408 of 432 cells;
   S8, S10 and S1 print 10. S9 prints 15–17 digits in all 96 numeric cells. Article Tables 3–5
   print all 30 numeric cells at 15–17 digits, Table 2 all 18 at 10 or fewer.
2. **The article tables are rows of the supplementary tables.** Table 2 = S1 rows 1–6; Table 3
   SF6 temperature = S8 location 1 at 00:00–03:00 (rows 1, 4, 7, 10); Table 3 key location 1 and
   Table 4 = S4 at the same hours (rows 1, 5, 9, 13); Table 5 = S10 active load and S9 average
   leakage current at 00:00–04:00. All three Table 4 columns are headed "Key Loc. 1 Temp./(℃)";
   in S4 they are key locations 1, 2 and 3.
3. **Time grids.** S4, S6–S10 cover 2024-01-01 (15, 20 or 60-minute steps); S1 covers
   2024-01-15 16:13–22:13 in 20-minute steps.
4. **Sample statistics** of each reproduced series sit near the generator's parameters: for
   example S6 mean 6.2071, SD 0.0437; S7 mean 0.5500, SD 0.0100; S4 key location 1 mean 30.2673,
   SD 0.9131; S10 active load mean 98.1785, SD 10.6977.
5. **The text's round numbers are the parameters.**
   - Normal operation section: "The SF6 gas density stays within 6.2 ± 0.1 kg/m³, with pressure
     maintained at 0.55 ± 0.01 MPa." 70 of 72 S6 densities and 49 of 72 S7 pressures fall in
     those ranges.
   - Leak paragraph: "the gas density decreased from 6.2 kg/m³ to 6.1 kg/m³, while the pressure
     dropped from 0.55 MPa to 0.54 MPa", and temperature "from 25 °C to 24.8–24.9 °C". Table 2
     itself starts at 6.234693922 kg/m³, 0.565960797 MPa and 25.09485586 °C, and its rows go
     down to 5.874724005 kg/m³ and 0.514439886 MPa.
   - Table 3 paragraph: "when arrester leakage current exceeds 25 mA, the adjacent SF6 gas
     temperature rises from 25 °C to 26 °C", and GIS components "from 30 °C to 31–32 °C". No hour
     of S9 exceeds 25 mA (range 18.169–21.188 mA).
   - Normal operation: "The leakage current of surge arresters is less than 20 mA"; 9 of 24 S9
     hourly averages are 20 mA or more.
6. **Table S9 is internally inconsistent.** The "maximum" leakage current is below the "average"
   in 13 of 24 rows, the "minimum" above the "average" in 10 rows and above the "maximum" in 13
   rows. The voltage level column is 100 in every row.

No figure plots the reproduced series. Figs. 3–5 show SF6 density, pressure and temperature as
one curve across six or seven operating conditions, Fig. 6 leakage current against voltage level, and
Figs. 7–12 electrical quantities across five load levels in two periods; none has a time axis
for 2024-01-01, so no overlay was made.

## Not explained

- **Table S1** (leak event, 19 rows × 5 numeric columns, 95 cells) and the article's **Table 2**
  (its first 6 rows, 18 cells). Not reproduced. The S1 density and pressure fall over the leak, so
  they may be a trend plus noise; the standard screen and a seed sweep found no stream (see
  below).
- **Table S9** (surge arrester leakage current, 24 rows: average, maximum, minimum, uncertainty;
  96 cells) and the article's **Table 5** leakage current column (5 cells). Not reproduced.
- **Evidence for both.** `screen/` holds the `rngdetect` 0.6.1 screen of `table_s1_leak_comparison.csv`
  and `table_s9_leakage_current.csv` (CPU, standard matchers, 34,246 streams over 1,105 seeds and
  31 generator variants): no hits. `screen/seed_sweep.py` tries NumPy legacy seeds 0–10,000
  (uniform and normal, first 6,000 draws, strides 1–5, any affine map) on the first four values of
  each S1 and S9 column; `screen/seed_sweep_result.txt` lists no match except its two controls
  (S10 and S4 at seed 42).
- **Draws 0–1151 and 1488–1655** of the seed-42 stream match no published value. 1,152 draws could
  be, for example, 48 × 24 values; 168 could be 7 × 24. Neither was found among the files.
- **Tables S2, S3, S5 and S11** hold counts, zeros, a leak record and switch states; they were not
  tested.
- **The 10-digit cells.** Why S8, S10 and 24 cells of S4/S6/S7 hold 10 significant digits while
  the rest hold the full double is not known.

## Open checks

- A Research Square or other preprint of this article was not searched for; Europe PMC lists no
  preprint.
- Whether S1 and S9 come from a generator outside the screen's index, or from transformed draws
  of the seed-42 stream, is open.
- A deep (order-free and trend) screen of S1 and S9 was not completed on CPU.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- NumPy's legacy `normal(loc, scale)` returns `loc + scale * g`, where `g` comes from the polar
  Box–Muller method, which makes standard normals in pairs and caches the second. The cache
  carries over from one call to the next, so stream positions simply count standard-normal
  draws from the seed, whatever the call sizes.
- The scalar calls `np.random.normal(100, 10)` give bit-identical values to
  `100 + 10 * z` with `z` from `np.random.normal(0, 1, n)`; the hand-check in *How to reproduce*
  uses that form.
- In *Generator details* below, the screen names the columns by their first value
  (`column '6.208423048813481'`) because each file's header shares a line with its first row:
  block F1B1 is Table S6 and F2B1 is Table S7. The screen flagged only these two tables; S4, S8,
  S10 and the article's Tables 3–5 were found for this repository.
- `replay.py` counts a cell as reproduced when its text equals the generated value, or the
  generated value rounded to the cell's number of decimals.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column '6.208423048813481' | `np.random.seed(42)`, then `np.random.normal(6.2, 0.05, 1728)` | — | 1656–1727 | 72 of 72 |
| F2B1 | , column '0.5536728731340135' | `np.random.seed(42)`, then `np.random.normal(0.55, 0.01, 1800)` | — | 1728–1799 | 72 of 72 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table_s1_leak_comparison.csv`, `table_s4_gis_temperature.csv`, `table_s6_sf6_density.csv`, `table_s7_sf6_pressure.csv`, `table_s8_sf6_temperature.csv`, `table_s9_leakage_current.csv`, `table_s10_system_load.csv` | the supplementary tables, transcribed cell for cell |
| `article_tables_2_to_5.csv` | the article's Tables 2–5, transcribed from the Europe PMC XML |
| `transcribe.py` | writes the CSV files above from the downloaded archive and XML under `sources/` |
| `replay.py` | regenerates the values with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `compare.csv` | table, row, time, column, stream position, published, generated (exact) and diff for all 721 cells |
| `checks.py` | consistency checks that need no generator |
| `screen/` | `rngdetect` screen output for S1 and S9, and the seed sweep with its result |
| `requirements.txt` | `numpy` |
| `sources/` | downloaded article, XML and supplementary archive; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated.** None in the article.
