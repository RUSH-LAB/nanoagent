"""What every triage-root-cause verifier shares: the service catalog's dependency export and the alert export read
into the student's services (each alerting service's first alert time), the student's checks.root_cause, the
answer's lines, and the check of the final reply."""

import csv
import json
import re
from pathlib import Path

from checks import root_cause

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def root_lines(case):
    """'Root cause: X', 'Took down: N', 'Other sources: a, b' (or none)."""
    services = {}
    with open(FILES / case / "dependencies.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            services.setdefault(row["service"], {"alert": None, "depends_on": []})["depends_on"].append(row["depends_on"])
            services.setdefault(row["depends_on"], {"alert": None, "depends_on": []})
    with open(FILES / case / "alerts.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            entry = services[row["service"]]
            entry["alert"] = min(filter(None, [entry["alert"], row["fired_at"]]))
    root, blast, blasts = root_cause(services)
    others = sorted(name for name in blasts if name != root)
    return [f"Root cause: {root}", f"Took down: {blast}", f"Other sources: {', '.join(others) or 'none'}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_root(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines[2:3] and expected_lines[2].startswith("Other sources: ") and lines[2].startswith("Other sources: "):
        # the other sources in any order
        given = sorted(lines[2].removeprefix("Other sources: ").split(", "))
        lines = [*lines[:2], "Other sources: " + ", ".join(given), *lines[3:]]
    for i, want in enumerate(expected_lines):
        got = lines[i] if i < len(lines) else "nothing"
        if got != want:
            return {"correct": False, "reason": f"line {i + 1} of the answer is {got} where it should be {want}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines {lines[len(expected_lines):]}"}
    return {"correct": True, "reason": "the root cause, its blast radius and the other sources match"}
