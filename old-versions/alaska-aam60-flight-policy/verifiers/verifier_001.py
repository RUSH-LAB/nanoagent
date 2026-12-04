"""Use case 001 of alaska-aam60-flight-policy: is the result right?

The reply's last line for each label (bullets, bold, $, spaces and letter case ignored) must give EXPECTED's value.
"""

import json
import re
from pathlib import Path

EXPECTED = [["Decision", "book"], ["Flight", "AS 2392"], ["Cabin", "economy"]]


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    found = {}
    for line in replies[-1].splitlines():
        line = re.sub(r"^\s*(?:[-*+]|\d+[.)]|#+)\s+", "", re.sub(r"\*\*|__|`", "", line)).strip()
        match = re.match(r"([^:]+?)\s*:\s*(.*)$", line)
        if match:
            found[re.sub(r"\s+", " ", match.group(1)).strip().lower()] = re.sub(r"\s+", "", match.group(2).rstrip().rstrip(".").replace("$", "")).lower()
    for label, value in EXPECTED:
        got = found.get(label.lower())
        if got is None:
            return {"correct": False, "reason": f"the reply has no '{label}:' line"}
        if got != re.sub(r"\s+", "", value).lower():
            return {"correct": False, "reason": f"the reply gives {label}: {got}, not {value}"}
    return {"correct": True, "reason": "the reply gives " + ", ".join(f"{label}: {value}" for label, value in EXPECTED)}
