"""Use case 004 of traffic-light-schedule-evaluator: is crossings.csv right?

crossings.csv must hold the header and exactly EXPECTED's rows in order; whitespace around cells, letter case, a BOM and blank lines are ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [['arrival_id', 'signal', 'may_cross', 'next_crossing_time', 'wait_seconds'],
 ['p1', 'yellow', 'no', '160', '30'],
 ['p2', 'red', 'no', '160', '25'],
 ['p3', 'green', 'yes', '160', '0'],
 ['p4', 'red', 'no', '160', '1'],
 ['p5', 'green', 'yes', '129', '0'],
 ['p6', 'yellow', 'no', '160', '26']]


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
