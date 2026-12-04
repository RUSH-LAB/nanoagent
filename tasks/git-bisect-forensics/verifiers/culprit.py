"""What every git-bisect-forensics verifier checks: the final reply's last <answer> block holds exactly one line
"<test id>: first bad <id>, last good <id>, skipped <ids, oldest first, comma separated, or none>" per test bad
at the newest commit, in A to Z order of test id, as SKILL.md states, ignoring only whitespace and blank lines."""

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


def check_culprits(run, expected):
    """Whether the answer has one right line per test of ``expected``, a list of (test, first bad, last good, skipped)."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = [f"{test}: first bad {first_bad}, last good {last_good}, skipped {', '.join(skipped) or 'none'}" for test, first_bad, last_good, skipped in expected]
    for line, want in zip(lines, wanted):
        if re.sub(r"\s", "", line) != re.sub(r"\s", "", want):
            return {"correct": False, "reason": f"the answer says {line!r}, not {want!r}"}
    if len(lines) != len(wanted):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(wanted)}: {lines}"}
    return {"correct": True, "reason": "every test's culprit is right"}
