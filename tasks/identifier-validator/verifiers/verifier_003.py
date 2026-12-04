"""Use case 003 of identifier-validator: are the normalised text, verdict, reason and check digits right?

For a single identifier the last "Normalized:", "Valid:", "Reason:" and "Check:" lines of the final reply count
(bullets, bold, backticks and letter case of labels and of yes/no/none optional). For a list, results.csv must have
the header normalized,valid,reason,check and EXPECTED's rows in order (whitespace around cells, a BOM and blank
lines ignored; yes/no/none in any case).
"""

import csv
import json
import re
from pathlib import Path

EXPECTED = {
    "file": None,
    "rows": [
        [
            "DE893704004405320130001",
            "no",
            "bad-length",
            "54"
        ]
    ]
}


def check(run):
    fields = ["normalized", "valid", "reason", "check"]
    want = [[row[0]] + [cell.lower() for cell in row[1:]] for row in EXPECTED["rows"]]
    if EXPECTED["file"] is None:
        entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
        replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
        if not replies:
            return {"correct": False, "reason": "the agent never replied"}
        stated = {}
        for line in replies[-1].splitlines():
            match = re.fullmatch(r"[\s*\-•>]*(normalized|valid|reason|check)[\s*]*:[\s*`]*([A-Za-z0-9-]+)[\s*`.]*", line, re.IGNORECASE)
            if match:
                stated[match.group(1).lower()] = match.group(2)
        missing = [field for field in fields if field not in stated]
        if missing:
            return {"correct": False, "reason": f"the reply has no {missing[0].capitalize()}: line"}
        got = [[stated["normalized"]] + [stated[field].lower() for field in fields[1:]]]
    else:
        path = Path(run) / "workspace" / EXPECTED["file"]
        if not path.is_file():
            return {"correct": False, "reason": f"{EXPECTED['file']} was not written"}
        rows = [[cell.strip() for cell in row] for row in csv.reader(path.read_text(encoding="utf-8-sig").splitlines())]
        rows = [row for row in rows if any(row)]
        if not rows or [cell.lower() for cell in rows[0]] != fields:
            return {"correct": False, "reason": f"the header is {rows[0] if rows else 'missing'}, not {fields}"}
        if any(len(row) != 4 for row in rows[1:]):
            return {"correct": False, "reason": "a row does not have 4 cells"}
        got = [[row[0]] + [cell.lower() for cell in row[1:]] for row in rows[1:]]
    if len(got) != len(want):
        return {"correct": False, "reason": f"{len(got)} results, not {len(want)}"}
    for index, (g, w) in enumerate(zip(got, want)):
        for field, a, b in zip(fields, g, w):
            if a != b:
                return {"correct": False, "reason": f"identifier {index + 1}: {field} is {a}, not {b}"}
    return {"correct": True, "reason": "every value matches"}
