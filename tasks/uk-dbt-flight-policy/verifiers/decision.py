"""What every uk-dbt-flight-policy verifier checks: the final reply's last <answer> block holds exactly one line per
traveller, in the order of travel_requests.csv, "<name>: BOOK|FLAG_FOR_APPROVAL <offer id>" or "<name>: REFUSE", as SKILL.md states."""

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


def check_decisions(run, expected):
    """Whether the answer is the expected lines, one per traveller, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for got, want in zip(lines, expected):
        if got != want:
            return {"correct": False, "reason": f"the answer has {got!r} where {want!r} belongs"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}: {lines}"}
    return {"correct": True, "reason": "every traveller's decision is right"}
