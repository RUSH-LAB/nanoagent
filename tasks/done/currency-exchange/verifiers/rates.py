"""What every currency-exchange verifier shares: the student's checks.expected on the case's request, over the ECB
facts saved in ecb.py, written in SKILL.md's form, and the check of the final reply's last <answer> block."""

import json
import re
from pathlib import Path

from checks import expected
from contract import Status

ANSWERS = {Status.NO_RATE: "No rate"}


def conversion(amount, source, target, date):
    """The answer's lines: the rate day and the converted amount with its code, or "No rate"."""
    status, fact, _, to_code, rate_date, total = expected(amount, source, target, date)
    if status is Status.CONVERTED:
        return [f"Rate date: {rate_date}", f"Converted: {total} {to_code}"]
    if status not in ANSWERS:
        raise ValueError(f"a case the skill does not cover: {fact}")
    return [ANSWERS[status]]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_conversion(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected_lines:
        return {"correct": False, "reason": f"the answer is {lines}, not {expected_lines}"}
    return {"correct": True, "reason": "the conversion is right"}
