"""Use case 005 of pt-edgar-extractor: does the reply end with the right revenue, net income and total assets?

For each of "Revenue:", "Net income:" and "Total assets:" the last such line counts (bullets, bold, letter case,
"$" and thousands commas optional); it must hold EXPECTED's whole number of dollars, or "none" where EXPECTED is None.
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "revenue": 18452000000,
    "net income": 1907000000,
    "total assets": 41330000000,
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        line = line.replace("*", "").replace("`", "").strip(" \t-•|")
        match = re.fullmatch(r"(?i)(revenue|net income|total assets)\s*:\s*(none|(-)?\s*\$?\s*(-)?(\d{1,3}(?:,\d{3})+|\d+))\.?", line)
        if match:
            if match.group(2).lower() == "none":
                value = None
            elif match.group(3) and match.group(4):
                continue
            else:
                value = int(match.group(5).replace(",", "")) * (-1 if match.group(3) or match.group(4) else 1)
            stated[match.group(1).lower()] = value
    for name, amount in EXPECTED.items():
        if name not in stated:
            return {"correct": False, "reason": f"the reply has no line \"{name}: ...\""}
        if stated[name] != amount:
            return {"correct": False, "reason": f"the reply gives {name} {stated[name]}, not {amount}"}
    return {"correct": True, "reason": "all three figures are right"}
