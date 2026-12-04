"""Use case 001 of grade-calculator: is grades.csv right?

grades.csv must hold the header student,percent,letter and exactly EXPECTED's rows in order, whitespace
around cells ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [["Maya", "86.50", "B"], ["Jonah", "68.25", "D"], ["Sofia", "95.75", "A"], ["Liam", "54.00", "F"]]


def check(run):
    path = Path(run) / "workspace" / "grades.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no grades.csv"}
    try:
        rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))) if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"grades.csv is not a readable CSV: {error}"}
    if not rows or rows[0] != ["student", "percent", "letter"]:
        return {"correct": False, "reason": f"grades.csv's header is {rows[0] if rows else None}, not ['student', 'percent', 'letter']"}
    if len(rows) - 1 != len(EXPECTED):
        return {"correct": False, "reason": f"grades.csv has {len(rows) - 1} rows, not {len(EXPECTED)}"}
    for got, want in zip(rows[1:], EXPECTED):
        if got != want:
            return {"correct": False, "reason": f"grades.csv has the row {got}, not {want}"}
    return {"correct": True, "reason": "grades.csv holds every student's right percentage and letter"}
