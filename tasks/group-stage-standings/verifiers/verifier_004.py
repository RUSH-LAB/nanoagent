"""Use case 004 of group-stage-standings: is standings.csv right?

standings.csv must hold the header and exactly EXPECTED's rows in rank order, whitespace around cells ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [
    ["position", "team", "played", "won", "drawn", "lost", "goals_for", "goals_against", "goal_difference", "points"],
    ["1", "Northfield", "3", "2", "1", "0", "2", "0", "2", "7"],
    ["2", "Lakeview", "3", "1", "1", "1", "3", "2", "1", "4"],
    ["3", "Riverside", "3", "1", "1", "1", "3", "2", "1", "4"],
    ["4", "Hillcrest", "3", "0", "1", "2", "0", "4", "-4", "1"],
]


def check(run):
    path = Path(run) / "workspace" / "standings.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no standings.csv"}
    try:
        rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))) if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"standings.csv is not a readable CSV: {error}"}
    if not rows or rows[0] != EXPECTED[0]:
        return {"correct": False, "reason": f"standings.csv's header is {rows[0] if rows else None}, not {EXPECTED[0]}"}
    if len(rows) != len(EXPECTED):
        return {"correct": False, "reason": f"standings.csv has {len(rows) - 1} teams, not {len(EXPECTED) - 1}"}
    for got, want in zip(rows[1:], EXPECTED[1:]):
        if got != want:
            return {"correct": False, "reason": f"standings.csv has the row {got}, not {want}"}
    return {"correct": True, "reason": "standings.csv holds the right table"}
