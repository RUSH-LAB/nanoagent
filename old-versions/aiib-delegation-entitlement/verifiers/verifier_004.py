"""Use case 004 of aiib-delegation-entitlement: is the result right?

entitlements.csv must hold exactly EXPECTED's header and rows in this order; whitespace around cells, a BOM and blank lines are ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = {
    "entitlements.csv": [
        ["traveler", "entitled_cabin", "upgrade_levels", "traveler_pays", "trip_approver", "budget_holder_approver"],
        ["E4", "economy", "2", "4300.00", "E2", ""],
        ["E5", "business", "0", "", "E4", ""],
        ["E6", "economy", "1", "1710.00", "E5", ""],
        ["E3", "business", "0", "", "E2", "E5"],
        ["E8", "business", "1", "2610.00", "E3", "E5"],
    ]
}


def check(run):
    for name, want in EXPECTED.items():
        path = Path(run) / "workspace" / name
        if not path.is_file():
            return {"correct": False, "reason": f"there is no {name}"}
        try:
            rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))) if any(cell.strip() for cell in row)]
        except (UnicodeDecodeError, csv.Error) as error:
            return {"correct": False, "reason": f"{name} is not a readable CSV: {error}"}
        if not rows or rows[0] != want[0]:
            return {"correct": False, "reason": f"{name}'s header is {rows[0] if rows else None}, not {want[0]}"}
        if len(rows) != len(want):
            return {"correct": False, "reason": f"{name} has {len(rows) - 1} rows, not {len(want) - 1}"}
        for got, expected in zip(rows[1:], want[1:]):
            if got != expected:
                return {"correct": False, "reason": f"{name} has the row {got}, not {expected}"}
    return {"correct": True, "reason": f"{', '.join(EXPECTED)} {'is' if len(EXPECTED) == 1 else 'are'} right"}
