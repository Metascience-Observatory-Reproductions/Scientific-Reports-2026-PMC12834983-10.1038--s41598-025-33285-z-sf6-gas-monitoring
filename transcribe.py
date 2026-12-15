"""Transcribe the published values into this repository's CSV files.

Reads (not committed, see .gitignore):
  sources/zip/MOESM1/Supplementary experimental data/Table S*.csv
      the files inside the article's supplementary archive 41598_2025_33285_MOESM1_ESM.zip
  sources/10.1038--s41598-025-33285-z.xml
      the article's JATS XML from Europe PMC (Tables 2-5)

Writes the committed CSV files: one per numeric supplementary table, and
article_tables_2_to_5.csv. Every value is kept exactly as the cell text appears in the source.

The supplementary CSV files are UTF-8, but every header cell (and some category cells) lost the
last byte of a Chinese character, and with it the line ending that followed: the first data row
shares a line with the header. This script restores those line breaks before splitting rows.
The column names below are English translations of the Chinese headers.
"""

import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUPP = HERE / "sources" / "zip" / "MOESM1" / "Supplementary experimental data"
XML = HERE / "sources" / "10.1038--s41598-025-33285-z.xml"

TABLES = {
    # out file: (supplementary file, English column names (Chinese header))
    "table_s1_leak_comparison.csv": ("Table S1 Compare data before and after the leak.csv", [
        "Leak event number (泄漏事件编号)", "Timestamp (时间戳)", "SF6 gas density (kg/m3) (SF6气体密度)",
        "SF6 gas pressure (MPa) (SF6气体压力)", "Temperature location 1 (°C) (温度位置1)",
        "Temperature location 2 (°C) (温度位置2)", "Temperature location 3 (°C) (温度位置3)"]),
    "table_s4_gis_temperature.csv": ("Table S4 GIS device temperature data.csv", [
        "Timestamp (时间戳)", "Key location 1 temperature (°C) (关键部位1温度)",
        "Key location 2 temperature (°C) (关键部位2温度)", "Key location 3 temperature (°C) (关键部位3温度)"]),
    "table_s6_sf6_density.csv": ("Table S6 SF6 gas density data.csv", [
        "Timestamp (时间戳)", "SF6 gas density (kg/m3) (SF6气体密度)"]),
    "table_s7_sf6_pressure.csv": ("Table S7 SF6 gas pressure data.csv", [
        "Timestamp (时间戳)", "SF6 gas pressure (MPa) (SF6气体压力)"]),
    "table_s8_sf6_temperature.csv": ("Table S8 SF6 gas temperature data.csv", [
        "Timestamp (时间戳)", "Temperature location 1 (°C) (温度位置1)",
        "Temperature location 2 (°C) (温度位置2)", "Temperature location 3 (°C) (温度位置3)"]),
    "table_s9_leakage_current.csv": ("Table S9 Surge arrester leakage current data.csv", [
        "Timestamp (时间戳)", "Voltage level (电压水平)", "Average leakage current (mA) (泄露电流平均值)",
        "Maximum leakage current (mA) (泄露电流最大值)", "Minimum leakage current (mA) (泄露电流最小值)",
        "Uncertainty (mA) (不确定度)"]),
    "table_s10_system_load.csv": ("Table S10 System load data.csv", [
        "Time range (时间范围)", "Active load (MW) (有功负荷)", "Reactive load (Mvar) (无功负荷)"]),
}


def data_rows(path):
    text = path.read_bytes().decode("utf-8", errors="replace")
    # a lost line ending shows as '?' or U+FFFD directly followed by the next row's first field
    text = re.sub(r"[?�](?=(\d+,)?\d{4}[-/]\d)", "?\n", text)
    rows = [line.rstrip("\r").split(",") for line in text.split("\n") if line.strip()]
    return [r for r in rows if re.match(r"(\d+,)?\d{4}[-/]", ",".join(r))]


def main():
    for out, (src, cols) in TABLES.items():
        rows = data_rows(SUPP / src)
        with open(HERE / out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["row"] + cols)
            for i, r in enumerate(rows, 1):
                w.writerow([i] + r[:len(cols)])
        print(f"{out}: {len(rows)} rows from '{src}'")

    xml = XML.read_text(encoding="utf-8")
    with open(HERE / "article_tables_2_to_5.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["table", "row", "Time", "column", "cell_text"])
        n = 0
        for tw in re.findall(r"<table-wrap.*?</table-wrap>", xml, re.S):
            label = re.search(r"<label>(.*?)</label>", tw).group(1)
            if label not in ("Table 2", "Table 3", "Table 4", "Table 5"):
                continue
            trs = re.findall(r"<tr.*?</tr>", tw, re.S)
            cells = [[re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip()
                      for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)] for tr in trs]
            head = cells[0]
            for i, r in enumerate(cells[1:], 1):
                for j in range(1, len(r)):
                    # Table 4 prints "Key Loc. 1 Temp./(℃)" over all three columns; keep its position
                    name = head[j] + (f" [column {j}]" if label == "Table 4" else "")
                    w.writerow([label, i, r[0], name, r[j]])
                    n += 1
        print(f"article_tables_2_to_5.csv: {n} cells from Tables 2-5 of the article XML")


if __name__ == "__main__":
    main()
