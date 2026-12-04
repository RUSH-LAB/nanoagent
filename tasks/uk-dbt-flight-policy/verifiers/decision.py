"""What every uk-dbt-flight-policy verifier checks: the final reply's last <answer> block holds exactly
"Decision: BOOK|FLAG_FOR_APPROVAL|REFUSE" and, unless refused, then "Offer: <offer id>", as SKILL.md states."""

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


def check_decision(run, expected):
    """Whether the answer is expected["decision"] and, unless refused, expected["offer"]."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = [f"Decision: {expected['decision']}"] + ([f"Offer: {expected['offer']}"] if expected["offer"] else [])
    if lines != wanted:
        return {"correct": False, "reason": f"the answer is {lines}, not {wanted}"}
    return {"correct": True, "reason": " ".join(wanted)}
