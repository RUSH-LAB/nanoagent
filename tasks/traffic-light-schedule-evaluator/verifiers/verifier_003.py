"""Use case 003 of traffic-light-schedule-evaluator: is crossings.csv right?

crossings.csv must hold the header and exactly EXPECTED's rows in order; whitespace around cells, letter case, a BOM and blank lines are ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [['arrival_id', 'signal', 'may_cross', 'next_crossing_time', 'wait_seconds'],
 ['v1', 'red', 'no', '20', '10'],
 ['v2', 'red', 'no', '50', '15'],
 ['v3', 'red', 'no', '50', '1'],
 ['v4', 'green', 'yes', '50', '0'],
 ['v5', 'yellow', 'no', '80', '18']]


def check(run):
    path = Path(run) / "workspace" / "crossings.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no crossings.csv"}
    try:
        rows = [[cell.strip().lower() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))) if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"crossings.csv is not a readable CSV: {error}"}
    want = [[cell.lower() for cell in row] for row in EXPECTED]
    if not rows or rows[0] != want[0]:
        return {"correct": False, "reason": f"crossings.csv's header is {rows[0] if rows else None}, not {EXPECTED[0]}"}
    got, need = rows[1:], want[1:]
    if len(got) != len(need):
        return {"correct": False, "reason": f"crossings.csv has {len(got)} rows, not {len(need)}"}
    for row, expected in zip(got, need):
        if row != expected:
            return {"correct": False, "reason": f"crossings.csv has the row {row} where {expected} belongs"}
    return {"correct": True, "reason": "crossings.csv holds the right rows"}
