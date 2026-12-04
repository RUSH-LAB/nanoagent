"""Use case 004 of bill-split: does the reply end with each person's share and the total?

Each "Name: $12.34" line (bullets, bold and the $ optional) is read; the last line for each name and for
"Total" counts, and each must hold EXPECTED's amount.
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "total": "143.50",
    "shares": {
        "Ana": "67.42",
        "Ben": "57.32",
        "Cleo": "0.00",
        "Dev": "12.22",
        "Ivy": "6.54"
    }
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•|]*([A-Za-z][A-Za-z '.-]*?)[\s*]*[:|][\s*]*\$?\s*(\d+\.\d{2})[\s*|]*", line)
        if match:
            stated[match.group(1).strip().lower()] = match.group(2)
    wanted = {**{person.lower(): owes for person, owes in EXPECTED["shares"].items()}, "total": EXPECTED["total"]}
    for name, amount in wanted.items():
        if name not in stated:
            return {"correct": False, "reason": f"the reply has no line \"{name}: $...\""}
        if stated[name] != amount:
            return {"correct": False, "reason": f"the reply gives {name} {stated[name]}, not {amount}"}
    return {"correct": True, "reason": "every share and the total are right"}
