"""Use case 002 of access-control-policy-evaluator: is the result right?

memberships.csv, decisions.csv must hold exactly EXPECTED's header and rows in this order; whitespace around cells, a BOM and blank lines are ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = {
    "memberships.csv": [["user", "groups"], ["dana", "admins;everyone;oncall;sre"], ["eli", "admins;everyone;oncall;sre"], ["fay", "everyone"], ["gus", "everyone"], ["hana", ""]],
    "decisions.csv": [
        ["user", "resource", "action", "allowed", "reason", "allow_rules", "deny_rules"],
        ["dana", "prod", "delete", "false", "default-deny", "", ""],
        ["dana", "prod", "read", "true", "allow", "r-everyone-read", ""],
        ["dana", "prod", "write", "false", "default-deny", "", ""],
        ["dana", "prod/db", "delete", "true", "allow", "r-oncall-write", ""],
        ["dana", "prod/db", "read", "true", "allow", "r-everyone-read", ""],
        ["dana", "prod/db", "write", "true", "allow", "r-oncall-write", ""],
        ["dana", "prod/db/backups", "delete", "false", "explicit-deny", "r-oncall-write", "r-backup-nodelete"],
        ["dana", "prod/db/backups", "read", "true", "allow", "r-everyone-read", ""],
        ["dana", "prod/db/backups", "write", "true", "allow", "r-oncall-write", ""],
        ["dana", "staging", "delete", "false", "default-deny", "", ""],
        ["dana", "staging", "read", "false", "default-deny", "", ""],
        ["dana", "staging", "write", "false", "default-deny", "", ""],
        ["eli", "prod", "delete", "false", "default-deny", "", ""],
        ["eli", "prod", "read", "true", "allow", "r-everyone-read", ""],
        ["eli", "prod", "write", "false", "default-deny", "", ""],
        ["eli", "prod/db", "delete", "true", "allow", "r-oncall-write", ""],
        ["eli", "prod/db", "read", "true", "allow", "r-everyone-read", ""],
        ["eli", "prod/db", "write", "true", "allow", "r-oncall-write", ""],
        ["eli", "prod/db/backups", "delete", "false", "explicit-deny", "r-oncall-write", "r-backup-nodelete"],
        ["eli", "prod/db/backups", "read", "true", "allow", "r-everyone-read", ""],
        ["eli", "prod/db/backups", "write", "true", "allow", "r-oncall-write", ""],
        ["eli", "staging", "delete", "false", "default-deny", "", ""],
        ["eli", "staging", "read", "false", "default-deny", "", ""],
        ["eli", "staging", "write", "false", "default-deny", "", ""],
        ["fay", "prod", "delete", "false", "default-deny", "", ""],
        ["fay", "prod", "read", "true", "allow", "r-everyone-read", ""],
        ["fay", "prod", "write", "false", "default-deny", "", ""],
        ["fay", "prod/db", "delete", "false", "default-deny", "", ""],
        ["fay", "prod/db", "read", "true", "allow", "r-everyone-read", ""],
        ["fay", "prod/db", "write", "false", "default-deny", "", ""],
        ["fay", "prod/db/backups", "delete", "false", "explicit-deny", "", "r-backup-nodelete"],
        ["fay", "prod/db/backups", "read", "true", "allow", "r-everyone-read", ""],
        ["fay", "prod/db/backups", "write", "false", "default-deny", "", ""],
        ["fay", "staging", "delete", "false", "default-deny", "", ""],
        ["fay", "staging", "read", "false", "default-deny", "", ""],
        ["fay", "staging", "write", "false", "default-deny", "", ""],
        ["gus", "prod", "delete", "false", "default-deny", "", ""],
        ["gus", "prod", "read", "true", "allow", "r-everyone-read", ""],
        ["gus", "prod", "write", "false", "default-deny", "", ""],
        ["gus", "prod/db", "delete", "false", "default-deny", "", ""],
        ["gus", "prod/db", "read", "true", "allow", "r-everyone-read", ""],
        ["gus", "prod/db", "write", "false", "default-deny", "", ""],
        ["gus", "prod/db/backups", "delete", "false", "explicit-deny", "", "r-backup-nodelete"],
        ["gus", "prod/db/backups", "read", "true", "allow", "r-everyone-read", ""],
        ["gus", "prod/db/backups", "write", "false", "default-deny", "", ""],
        ["gus", "staging", "delete", "false", "default-deny", "", ""],
        ["gus", "staging", "read", "false", "default-deny", "", ""],
        ["gus", "staging", "write", "false", "explicit-deny", "", "r-gus-staging-deny"],
        ["hana", "prod", "delete", "false", "default-deny", "", ""],
        ["hana", "prod", "read", "false", "default-deny", "", ""],
        ["hana", "prod", "write", "false", "default-deny", "", ""],
        ["hana", "prod/db", "delete", "false", "default-deny", "", ""],
        ["hana", "prod/db", "read", "false", "default-deny", "", ""],
        ["hana", "prod/db", "write", "false", "default-deny", "", ""],
        ["hana", "prod/db/backups", "delete", "false", "default-deny", "", ""],
        ["hana", "prod/db/backups", "read", "false", "default-deny", "", ""],
        ["hana", "prod/db/backups", "write", "false", "default-deny", "", ""],
        ["hana", "staging", "delete", "false", "default-deny", "", ""],
        ["hana", "staging", "read", "true", "allow", "r-hana-staging", ""],
        ["hana", "staging", "write", "true", "allow", "r-hana-staging", ""],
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
