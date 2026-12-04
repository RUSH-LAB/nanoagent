"""Use case 003 of sportsbrief-factcheck: does the reply end with each claim's label and number?

Each "Claim N: label (number)" line is read (bullets, bold, backticks and letter case aside; "not_found" is taken
as "not found"); the last line for each claim counts. Every claim needs EXPECTED's label and number (none for
not found).
"""

import json
import re
from pathlib import Path

EXPECTED = [[1, 'supported', 24],
 [2, 'supported', 13],
 [3, 'contradicted', 7],
 [4, 'supported', 12],
 [5, 'contradicted', 95],
 [6, 'supported', 35],
 [7, 'not_found', None],
 [8, 'supported', 18],
 [9, 'contradicted', 101],
 [10, 'contradicted', 3]]


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        text = " ".join(line.replace("*", "").replace("`", "").replace("_", " ").split()).lower()
        text = re.sub(r"^[>\-•\s]*", "", text).rstrip(".")
        match = re.fullmatch(r"claim (\d+): (supported|contradicted|not found)(?: \((\d+)\))?", text)
        if match:
            stated[int(match.group(1))] = [match.group(2), int(match.group(3)) if match.group(3) else None]
    for number, label, observed in EXPECTED:
        wanted = [label.replace("_", " "), observed]
        if number not in stated:
            return {"correct": False, "reason": f"the reply has no \"Claim {number}:\" line"}
        if stated[number] != wanted:
            return {"correct": False, "reason": f"the reply gives claim {number} {stated[number]}, not {wanted}"}
    return {"correct": True, "reason": "every claim's label and number are right"}
