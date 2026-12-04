"""Use case 005 of model-swap-audit: is audit.csv right?

audit.csv must hold the header and exactly EXPECTED's rows in order, whitespace around cells, a BOM and blank lines ignored.
"""

import csv
import io
from pathlib import Path

EXPECTED = [
    ["call_id", "verdict", "matched_models"],
    ["c01", "swapped", "atlas-7b"],
    ["c02", "unverifiable", ""],
    ["c03", "unverifiable", ""],
    ["c04", "unknown", ""],
    ["c05", "unverifiable", ""],
    ["c06", "swapped", "borealis-13b;dynamo-70b"],
    ["c07", "unverifiable", ""],
    ["c08", "swapped", "dynamo-70b"],
    ["c09", "genuine", "borealis-13b;dynamo-70b"],
    ["c10", "genuine", "cobalt-34b"],
    ["c11", "swapped", "dynamo-70b"],
    ["c12", "genuine", "atlas-7b"],
    ["c13", "unverifiable", ""],
    ["c14", "unverifiable", ""],
    ["c15", "unknown", ""],
    ["c16", "unknown", ""],
    ["c17", "genuine", "atlas-7b"],
    ["c18", "unknown", ""],
    ["c19", "genuine", "cobalt-34b"],
    ["c20", "genuine", "atlas-7b"],
]


def check(run):
    path = Path(run) / "workspace" / "audit.csv"
    if not path.is_file():
        return {"correct": False, "reason": "there is no audit.csv"}
    try:
        rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))) if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"audit.csv is not a readable CSV: {error}"}
    if not rows or rows[0] != EXPECTED[0]:
        return {"correct": False, "reason": f"audit.csv's header is {rows[0] if rows else None}, not {EXPECTED[0]}"}
    got, want = rows[1:], EXPECTED[1:]
    if len(got) != len(want):
        return {"correct": False, "reason": f"audit.csv has {len(got)} rows, not {len(want)}"}
    for row, expected in zip(got, want):
        if row != expected:
            return {"correct": False, "reason": f"audit.csv has the row {row} where {expected} belongs"}
    return {"correct": True, "reason": "audit.csv holds the right rows"}
