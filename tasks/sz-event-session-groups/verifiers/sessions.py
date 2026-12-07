"""The shared solver and check of sz-event-session-groups: the case's events export read into minutes, the
submission's solve for the gap, and a check that compares the sessions, each with its event ids in order, the lines in
any order."""

import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def solve(events, gap):
    """The submission's solve (src/plugin/operation.py), over (event_id, user, minute) tuples."""
    rows = []
    for event_id, user, minute in sorted(events, key=lambda r: (r[1], r[2], r[0])):
        if not rows or rows[-1]["user"] != user or minute - rows[-1]["end"] > gap:
            rows.append({"user": user, "start": minute, "end": minute, "event_ids": [event_id]})
        else:
            rows[-1]["end"] = minute
            rows[-1]["event_ids"].append(event_id)
    return rows, len(rows)


def events(case: str):
    with (FILES / case / "events.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    stamps = [datetime.strptime(row["event_time"], "%Y-%m-%d %H:%M") for row in rows]
    first = min(stamps)
    return [(row["event_id"], row["user_id"], int((stamp - first).total_seconds()) // 60)
            for row, stamp in zip(rows, stamps)]


def expected(case: str, gap: int) -> list[str]:
    rows, _ = solve(events(case), gap)
    return [f"{row['user']}: {', '.join(row['event_ids'])}" for row in rows]


def sessions(lines):
    """The lines `<user>: <event id>, ...`, each as (user, its event ids in order), counted."""
    found = Counter()
    for line in lines:
        user, _, ids = line.partition(":")
        found[user.strip(), tuple(part.strip() for part in ids.split(",") if part.strip())] += 1
    return found


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_sessions(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"{len(got)} sessions given, not {len(expected)}"}
    extra = sessions(got) - sessions(expected)
    if extra:
        user, ids = sorted(extra, key=repr)[0]
        return {"correct": False, "reason": f"{user}'s session {list(ids)} is not one of the right sessions, in order"}
    return {"correct": True, "reason": "every user's events are split into the right sessions"}
