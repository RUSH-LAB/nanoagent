"""Use case 003 of access-control-policy-evaluator: is the result right?

memberships.csv, decisions.csv must hold exactly EXPECTED's header and rows in this order; whitespace around cells, a BOM and blank lines are ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = {
    "memberships.csv": [["user", "groups"], ["ivan", "staff"], ["jo", "staff"]],
    "decisions.csv": [
        ["user", "resource", "action", "allowed", "reason", "allow_rules", "deny_rules"],
        ["ivan", "drive", "read", "false", "explicit-deny", "staff-read", "drive-deny-ivan"],
        ["ivan", "drive/legal", "read", "false", "default-deny", "", ""],
        ["ivan", "drive/legal/contracts", "read", "false", "default-deny", "", ""],
        ["ivan", "drive/legal/contracts/2024", "read", "false", "default-deny", "", ""],
        ["jo", "drive", "read", "true", "allow", "staff-read", ""],
        ["jo", "drive/legal", "read", "true", "allow", "legal-jo", ""],
        ["jo", "drive/legal/contracts", "read", "true", "allow", "legal-jo", ""],
        ["jo", "drive/legal/contracts/2024", "read", "true", "allow", "legal-jo", ""],
    ],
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
