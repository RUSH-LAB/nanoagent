"""Use case 002 of keyword-rubric: does the reply end with each student's score?

Each "<student>: <score>" line (bullets, bold and letter case free) is read; the last line for each student counts,
and its number must equal EXPECTED's score (4, 4.0 and 4.00 alike).
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "A01": 4.0,
    "A02": 1.0,
    "A03": 4.0,
    "A04": 2.5,
    "A05": 1.0,
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•|]*([^\s:*|][^:*|]*?)[\s*]*[:|][\s*]*(\d+(?:\.\d+)?)[\s*|]*", line)
        if match:
            stated[match.group(1).strip().lower()] = match.group(2)
    for student, score in EXPECTED.items():
        got = stated.get(student.lower())
        if got is None:
            return {"correct": False, "reason": f"the reply has no line \"{student}: <score>\""}
        if abs(float(got) - score) > 1e-9:
            return {"correct": False, "reason": f"the reply scores {student} {got}, not {score}"}
    return {"correct": True, "reason": "every score is right"}
