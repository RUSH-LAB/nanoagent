"""Use case 002 of invoice-reconciliation: is balances.csv right?

balances.csv must hold the header and exactly EXPECTED's rows in order, whitespace around cells ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [
    ["invoice_id", "balance_cents"],
    ["INV-1041", "0"],
    ["INV-1042", "-3000"],
    ["INV-1043", "0"],
    ["INV-1044", "15950"],
    ["INV-1045", "7525"],
]


def check(run):
    path = Path(run) / "workspace" / "balances.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no balances.csv"}
    try:
        rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))) if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"balances.csv is not a readable CSV: {error}"}
    if not rows or rows[0] != EXPECTED[0]:
        return {"correct": False, "reason": f"balances.csv's header is {rows[0] if rows else None}, not {EXPECTED[0]}"}
    if len(rows) != len(EXPECTED):
        return {"correct": False, "reason": f"balances.csv has {len(rows) - 1} invoices, not {len(EXPECTED) - 1}"}
    for got, want in zip(rows[1:], EXPECTED[1:]):
        if got != want:
            return {"correct": False, "reason": f"balances.csv has the row {got}, not {want}"}
    return {"correct": True, "reason": "balances.csv holds the right balances"}
