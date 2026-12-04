"""Use case 001 of pt-news-asof: does the reply end with the right articles, in order?

The last "Selected: ..." line (bullets, bold, backticks and letter case optional) must list EXPECTED's ids in
order, comma-separated, or say "none" when EXPECTED is empty.
"""

import json
import re
from pathlib import Path

EXPECTED = ["n01", "n06", "n11"]


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    selected = None
    for line in replies[-1].splitlines():
        line = line.replace("*", "").replace("`", "").strip(" \t-•|")
        match = re.fullmatch(r"(?i)selected\s*:\s*(.*?)\.?", line)
        if match:
            text = match.group(1).strip()
            selected = [] if text.lower() == "none" else [part.strip() for part in text.split(",")]
    if selected is None:
        return {"correct": False, "reason": "the reply has no \"Selected: ...\" line"}
    if selected != EXPECTED:
        return {"correct": False, "reason": f"the reply selects {selected}, not {EXPECTED}"}
    return {"correct": True, "reason": "the selected articles and their order are right"}
