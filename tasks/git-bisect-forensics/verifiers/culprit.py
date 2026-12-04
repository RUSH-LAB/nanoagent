"""What every git-bisect-forensics verifier checks: the final reply's last <answer> block holds exactly the lines
"First bad: <id>", "Last good: <id>" and "Skipped: <ids, oldest first, comma separated>" or "Skipped: none",
as SKILL.md states, ignoring only whitespace and blank lines."""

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


def check_culprit(run, expected):
    """Whether the answer names expected["first_bad"], expected["last_good"] and expected["skipped"]."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = [
        f"First bad: {expected['first_bad']}",
        f"Last good: {expected['last_good']}",
        f"Skipped: {', '.join(expected['skipped']) or 'none'}",
    ]
    if len(lines) != len(wanted):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(wanted)}: {lines}"}
    for line, want in zip(lines, wanted, strict=True):
        if re.sub(r"\s", "", line) != re.sub(r"\s", "", want):
            return {"correct": False, "reason": f"the answer says {line!r}, not {want!r}"}
    return {"correct": True, "reason": "; ".join(wanted)}
