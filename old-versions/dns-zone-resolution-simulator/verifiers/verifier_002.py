"""Use case 002 of dns-zone-resolution-simulator: does resolutions.csv hold the right row for every lookup, in order?

The header must be exactly query,type,status,canonical_name,addresses; whitespace around cells, a BOM and blank
lines are ignored, type and status ignore letter case, and addresses are compared as a space-separated list.
"""

import csv
import io
from pathlib import Path

EXPECTED = [
    [
        "webmail.corp.test.",
        "A",
        "ANSWER",
        "mail.corp.test.",
        "198.51.100.25"
    ],
    [
        "intranet.corp.test.",
        "A",
        "NXDOMAIN",
        "portal.corp.test.",
        ""
    ],
    [
        "webmail.corp.test.",
        "AAAA",
        "NODATA",
        "mail.corp.test.",
        ""
    ],
    [
        "vpn.corp.test.",
        "AAAA",
        "ANSWER",
        "vpn.corp.test.",
        "2001:db8:10::1"
    ],
    [
        "old.corp.test.",
        "A",
        "CNAME_LOOP",
        "old.corp.test.",
        ""
    ],
    [
        "corp.test.",
        "AAAA",
        "NODATA",
        "corp.test.",
        ""
    ]
]


def check(run):
    path = Path(run) / "workspace" / "resolutions.csv"
    if not path.is_file():
        return {"correct": False, "reason": "resolutions.csv was not written"}
    text = path.read_text(encoding="utf-8").lstrip("\ufeff")
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text)) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != ["query", "type", "status", "canonical_name", "addresses"]:
        return {"correct": False, "reason": f"the header is {rows[0] if rows else 'missing'}"}
    got = []
    for row in rows[1:]:
        if len(row) != 5:
            return {"correct": False, "reason": f"the row {row} does not have 5 cells"}
        got.append([row[0], row[1].upper(), row[2].upper(), row[3], " ".join(row[4].split())])
    if len(got) != len(EXPECTED):
        return {"correct": False, "reason": f"{len(got)} rows, expected {len(EXPECTED)}"}
    for index, (row, expected) in enumerate(zip(got, EXPECTED), 1):
        if row != expected:
            return {"correct": False, "reason": f"row {index} is {row}, expected {expected}"}
    return {"correct": True, "reason": "every lookup resolves as expected"}
