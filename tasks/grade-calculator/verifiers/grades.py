"""What every grade-calculator verifier checks: grades.csv holds the header student,percent,letter and exactly
the expected rows in order, whitespace around cells, a BOM and blank lines ignored, as SKILL.md states."""

import csv
import io
from pathlib import Path


def check_grades(run, expected):
    """Whether the workspace's grades.csv holds exactly the rows ``expected`` under the stated header."""
    path = Path(run) / "workspace" / "grades.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no grades.csv"}
    try:
        rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))) if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"grades.csv is not a readable CSV: {error}"}
    if not rows or rows[0] != ["student", "percent", "letter"]:
        return {"correct": False, "reason": f"grades.csv's header is {rows[0] if rows else None}, not ['student', 'percent', 'letter']"}
    if len(rows) - 1 != len(expected):
        return {"correct": False, "reason": f"grades.csv has {len(rows) - 1} rows, not {len(expected)}"}
    for got, want in zip(rows[1:], expected):
        if got != want:
            return {"correct": False, "reason": f"grades.csv has the row {got}, not {want}"}
    return {"correct": True, "reason": "grades.csv holds every student's right percentage and letter"}
