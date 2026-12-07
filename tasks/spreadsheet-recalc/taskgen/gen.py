"""Writes each spreadsheet-recalc case's sheet as a CSV export (row n of the file is sheet row n, first column A),
from the old task's five sheets (old-versions/spreadsheet-recalc). Run from the repo root."""

import csv
import re
from pathlib import Path

ROOT = Path.cwd()
SHEETS = {
    "001": ("budget.csv", {
        "A1": "Rent", "B1": "1450", "A2": "Groceries", "B2": "612.38", "A3": "Utilities", "B3": "187.9",
        "A4": "Fun", "B4": "240", "A5": "Total", "B5": "=SUM(B1:B4)", "A6": "Average", "B6": "=AVERAGE(B1:B4)",
        "A7": "Rounded", "B7": "=ROUND(B6,1)", "A8": "Per person", "B8": "=B5/3", "A9": "Status",
        "B9": '=IF(B5>2500,"over","ok")'}),
    "002": ("q3_costs.csv", None),  # the old task's file as it was
    "003": ("loop.csv", {
        "A1": "5", "A2": "=IF(A1>0,A1*2,A3)", "A3": "=A2+1", "A4": "=IFERROR(A3,-1)", "A5": "=A1*3", "A6": "=B6",
        "B6": "=SUM(A1:A6)", "A7": "=A5+A4"}),
    "004": ("precedence.csv", {
        "A1": "=-2^2", "A2": "=2^3^2", "A3": "=10-4-3", "A4": '="b">"Apple"', "A5": '=5<"3"', "A6": "=1<2<3",
        "A7": "=TRUE+TRUE*3", "A8": "=2^0.5"}),
    "005": ("rounding.csv", {
        "A1": "7.245", "A2": "-2.5", "A3": "'12", "A4": "TRUE", "A5": "1234.5", "B1": "=ROUND(A1,2)",
        "B2": "=ROUND(A2,0)", "B3": "=COUNT(A1:A5,C1)", "B4": "=MIN(A3:A4)", "B5": "=ROUND(A5,-2)",
        "B6": "=SUM(A3,A1)", "B7": "=MAX(C1:C3)+C1", "B8": "=AVERAGE(A3:A4)"}),
}
for case, (name, cells) in SHEETS.items():
    folder = ROOT / "tasks/spreadsheet-recalc/use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    if cells is None:
        (folder / name).write_bytes((ROOT / "old-versions/spreadsheet-recalc/use-cases/files" / case / name).read_bytes())
        continue
    rows = max(int(re.sub(r"\D", "", cell)) for cell in cells)
    columns = max(ord(cell[0]) for cell in cells) - ord("A") + 1
    with open(folder / name, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        for row in range(1, rows + 1):
            writer.writerow([cells.get(f"{chr(ord('A') + col)}{row}", "") for col in range(columns)])
    print(case, name)
