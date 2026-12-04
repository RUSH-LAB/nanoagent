"""Use case 003 of kv-cache-planner: does the reply end with the six right sizes?

Each "<label>: <integer>" line (bullets, bold, letter case and thousands commas free) is read; the last line for
each label counts, and each must hold EXPECTED's integer.
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "Parameters": 70553706496,
    "Weight bytes": 141107412992,
    "KV bytes per token": 327680,
    "KV bytes per sequence": 1342177280,
    "Usable bytes": -95107412992,
    "Max batch": 0,
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•|]*([A-Za-z][A-Za-z ]*?)[\s*]*[:|][\s*`]*(-?\d{1,3}(?:,\d{3})+|-?\d+)[\s*`|]*", line)
        if match:
            stated[" ".join(match.group(1).lower().split())] = int(match.group(2).replace(",", ""))
    for label, value in EXPECTED.items():
        if label.lower() not in stated:
            return {"correct": False, "reason": f"the reply has no line \"{label}: <n>\""}
        if stated[label.lower()] != value:
            return {"correct": False, "reason": f"the reply gives {label} {stated[label.lower()]}, not {value}"}
    return {"correct": True, "reason": "all six sizes are right"}
