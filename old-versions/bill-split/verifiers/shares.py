"""What every bill-split verifier checks: the final reply's last <answer> block holds exactly one "Name: $12.34"
line per person in A to Z order, then "Total: $12.34", as SKILL.md states."""

import json
import re
from pathlib import Path


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()]


def check_shares(run, expected):
    """Whether the answer is expected["shares"] in A to Z order, then expected["total"]."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = [f"{name}: ${expected['shares'][name]}" for name in sorted(expected["shares"])] + [f"Total: ${expected['total']}"]
    if lines != wanted:
        return {"correct": False, "reason": f"the answer is {lines}, not {wanted}"}
    return {"correct": True, "reason": "every share and the total are right"}
