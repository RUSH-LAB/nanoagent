"""Use case 002 of traffic-light-schedule-evaluator: is crossings.csv right?

crossings.csv must hold the header and exactly EXPECTED's rows in order; whitespace around cells, letter case, a BOM and blank lines are ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [['arrival_id', 'signal', 'may_cross', 'next_crossing_time', 'wait_seconds'],
 ['bus-101', 'green', 'yes', '31', '0'],
 ['bus-102', 'yellow', 'no', '72', '32'],
 ['car-7', 'yellow', 'no', '20', '12'],
 ['car-8', 'red', 'no', '20', '10'],
 ['bus-103', 'yellow', 'no', '120', '45'],
 ['truck-2', 'green', 'yes', '72', '0'],
 ['car-9', 'red', 'no', '20', '1'],
 ['bus-104', 'green', 'yes', '120', '0'],
 ['truck-3', 'red', 'no', '12', '9'],
 ['car-10', 'green', 'yes', '400', '0'],
 ['bus-105', 'red', 'no', '30', '30'],
 ['truck-4', 'green', 'yes', '132', '0']]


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
