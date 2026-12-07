"""The five cases' shared solver: reads a web agent's run log as the person has it (a JSON Lines trace, a plain
text log or a dashboard's CSV export) and counts its retries with the student's log.py."""

import csv
import json
import re
from pathlib import Path

from contract import Outcome
from log import Event, retries

CASES = Path(__file__).resolve().parent.parent / "use-cases"
TEXT_LINE = re.compile(r"^\S+ \S+ INFO \[step (\d+)\] (\S+) on (\S+) -> (OK|FAILED)(?: \(.*\))?$")


def jsonl_events(path):
    """A JSON Lines trace: one object per step with step, url, action and status ok or error."""
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            if record["event"] == "action":
                events.append(Event(record["step"], record["url"], record["action"], Outcome.OK if record["status"] == "ok" else Outcome.FAIL))
    return events


def text_events(path):
    """A plain text log: an INFO line per step, '[step N] <action> on <url> -> OK' or '-> FAILED (<error>)'."""
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if match := TEXT_LINE.match(line):
            step, action, url, status = match.groups()
            events.append(Event(int(step), url, action, Outcome.OK if status == "OK" else Outcome.FAIL))
    return events


def csv_events(path):
    """A dashboard's CSV export: Step, Timestamp, Page URL, Action, Result (Success or Failure)."""
    with open(path, encoding="utf-8", newline="") as file:
        return [
            Event(int(row["Step"]), row["Page URL"], row["Action"], Outcome.OK if row["Result"] == "Success" else Outcome.FAIL)
            for row in csv.DictReader(file)
        ]


def answer(events):
    """The answer's lines: '<page state> | <action> | <retries>' per retried pair, or 'none'."""
    found = retries(sorted(events, key=lambda event: event.step))
    return [f"{state} | {action} | {count}" for state, action, count in found] or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" | ".join(cell.strip() for cell in line.split("|")) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    """Right when the answer holds exactly the expected lines, in any order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for line in lines:
        if line not in expected:
            return {"correct": False, "reason": f"the answer has the line {line!r}, which is not one of {expected!r}"}
    for line in expected:
        if lines.count(line) != 1:
            return {"correct": False, "reason": f"the answer holds the line {line!r} {lines.count(line)} times, not once"}
    return {"correct": True, "reason": "every retried action and its count is right"}
