"""Use case 001 of sportsbrief-budget: does the reply end with the best selection, its tokens and its importance?

The last "Selected: ...", "Tokens: N" and "Importance: N" lines count (bullets and bold allowed); the ids are
compared in order, "none" meaning an empty selection.
"""

import json
import re
from pathlib import Path

EXPECTED = {'selected': ['s01', 's02', 's03', 's06'], 'tokens': 56, 'importance': 29}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•>]*(selected|tokens|importance)[\s*]*:[\s*]*(.*?)[\s*.]*", line, re.IGNORECASE)
        if match:
            stated[match.group(1).lower()] = match.group(2).strip()
    for key in ("selected", "tokens", "importance"):
        if key not in stated:
            return {"correct": False, "reason": f"the reply has no \"{key.title()}:\" line"}
    if stated["selected"].strip("`").lower() == "none":
        selected = []
    else:
        selected = [part.strip(" `") for part in stated["selected"].split(",")]
    if selected != EXPECTED["selected"]:
        return {"correct": False, "reason": f"the reply selects {selected}, not {EXPECTED['selected']}"}
    for key in ("tokens", "importance"):
        if stated[key] != str(EXPECTED[key]):
            return {"correct": False, "reason": f"the reply gives {key} {stated[key]!r}, not {EXPECTED[key]}"}
    return {"correct": True, "reason": "the selection, its tokens and its importance are right"}
