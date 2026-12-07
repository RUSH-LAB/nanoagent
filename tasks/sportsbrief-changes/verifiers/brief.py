"""The five cases' shared solver and check (copied into tasks/sportsbrief-changes/verifiers/brief.py): reads the league's
event log (league_feed.csv), builds the brief with the student's rules.brief for the teams and last visit the message
gives, and checks the final reply's answer."""

import csv
import json
import re
from pathlib import Path

from rules import EVENT_KEYS, brief

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
NUMBERS = ("seq", "home_score", "away_score")


def read_feed(case):
    with open(FILES / case / "league_feed.csv", encoding="utf-8-sig", newline="") as file:
        return [{key: (int(row[key]) if key in NUMBERS else row[key]) if row[key] else None for key in EVENT_KEYS}
                for row in csv.DictReader(file)]


def solve(case, teams, since):
    """One line per entry of the brief: finals, then schedule changes, then players; ``Nothing new`` when empty."""
    found = brief(read_feed(case), teams, since)
    lines = [f"Final {f['game']}: {f['home']} {f['home_score']}, {f['away']} {f['away_score']}" for f in found["finals"]]
    for s in found["schedule_changes"]:
        line = f"{s['status'].capitalize()} {s['game']}: {s['home']} vs {s['away']}"
        lines.append(line + (f", now {s['new_date']}" if s["status"] == "rescheduled" else ""))
    lines += [f"Player {a['player']} ({a['team']}): {a['status']}" for a in found["availability"]]
    return lines or ["Nothing new"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        return {"correct": False, "reason": f"the brief is {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "the whole brief, in order"}
