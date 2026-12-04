"""Use case 001 of traffic-light-schedule-evaluator: is crossings.csv right?

crossings.csv must hold the header and exactly EXPECTED's rows in order; whitespace around cells, letter case, a BOM and blank lines are ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [['arrival_id', 'signal', 'may_cross', 'next_crossing_time', 'wait_seconds'],
 ['a-01', 'green', 'yes', '0', '0'],
 ['a-02', 'yellow', 'no', '27', '10'],
 ['a-03', 'red', 'no', '40', '15'],
 ['a-04', 'green', 'yes', '7', '0'],
 ['a-05', 'green', 'yes', '40', '0'],
 ['a-06', 'red', 'no', '27', '1'],
 ['a-07', 'yellow', 'no', '80', '20'],
 ['a-08', 'yellow', 'no', '47', '10'],
 ['a-09', 'red', 'no', '80', '1'],
 ['a-10', 'green', 'yes', '47', '0'],
 ['a-11', 'green', 'yes', '80', '0'],
 ['a-12', 'red', 'no', '27', '7']]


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
