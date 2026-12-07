"""The case input as the student's oracle takes it: the schedule export (schedule.csv) and the change log in posting
order (changes.csv); the oracle's result written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from contract import Announcement, Event
from oracle import replay

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


class Input:
    def __init__(self, initial_events, messages):
        self.initial_events, self.messages = initial_events, messages


def as_input(events, messages):
    return Input([Event(**event) for event in events], [Announcement(**message) for message in messages])


def read_input(case):
    with open(CASES / case / "schedule.csv", newline="", encoding="utf-8") as handle:
        events = [{"event_id": row["Session"], "title": row["Title"], "room": row["Room"],
                   "speakers": row["Speakers"].split(), "start": row["Start"], "end": row["End"]}
                  for row in csv.DictReader(handle)]
    with open(CASES / case / "changes.csv", newline="", encoding="utf-8") as handle:
        messages = [{"message_id": row["Message"], "text": row["Change"]} for row in csv.DictReader(handle)]
    return as_input(events, messages)


def lines(result):
    def speakers(names):
        return " ".join(names) if names else "none"

    return [
        *(f"Session {e['event_id']}: room {e['room']}, speakers {speakers(e['speakers'])}, {e['start_utc']} to {e['end_utc']}"
          for e in result["events"]),
        *(f"Cancelled: {key}" for key in result["cancelled_event_ids"]),
        *(f"Conflict: {c['event_ids'][0]} and {c['event_ids'][1]}, room {c['room'] or 'none'}, speakers "
          f"{speakers(c['shared_speakers'])}, {c['overlap_start_utc']} to {c['overlap_end_utc']}" for c in result["conflicts"]),
    ]


def expected_lines(case):
    return lines(replay(read_input(case)))


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_schedule(run, case):
    expected, got = expected_lines(case), answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for number, want in enumerate(expected):
        line = got[number] if number < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"answer line {number + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"extra answer lines {got[len(expected):]}"}
    return {"correct": True, "reason": "the final schedule, cancellations and conflicts all match"}
