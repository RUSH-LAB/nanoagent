"""Use case 001 of zl166-ranked-choice-recounter: does the reply end with the elimination order and the winner?

The last "Eliminated: a, b" line (or "Eliminated: none") and the last "Winner: name" line of the final reply
are read, bullets, bold and case ignored, and must match EXPECTED.
"""

import json
import re
from pathlib import Path

EXPECTED = {"eliminated": ["willow", "pine", "oak"], "winner": "maple"}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•]*(eliminated|winner)[\s*]*:[\s*]*(.*?)[\s*.]*", line, re.I)
        if match:
            stated[match.group(1).lower()] = match.group(2).lower()
    if "winner" not in stated or "eliminated" not in stated:
        return {"correct": False, "reason": "the reply lacks a \"Winner:\" or an \"Eliminated:\" line"}
    eliminated = [] if stated["eliminated"] == "none" else [name.strip() for name in stated["eliminated"].split(",")]
    if eliminated != EXPECTED["eliminated"]:
        return {"correct": False, "reason": f"the reply eliminates {eliminated}, not {EXPECTED['eliminated']}"}
    if stated["winner"] != EXPECTED["winner"]:
        return {"correct": False, "reason": f"the reply names {stated['winner']!r} the winner, not {EXPECTED['winner']!r}"}
    return {"correct": True, "reason": "the elimination order and the winner are right"}
