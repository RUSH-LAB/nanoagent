"""What every meeting-slot-finder verifier shares: the case's calendar exports (.ics) read into the student's people
and busy times for the dates asked about, the student's gaps.free_gaps over them, the earliest gap long enough
(the student's earliest-common-slot rule), written in SKILL.md's form, and the check of the final reply's answer."""

import json
import re
from datetime import date, timedelta
from pathlib import Path

from contract import Busy, Day, GapsInput, Person
from gaps import free_gaps

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
WEEKDAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
NONE = "No slot"


def events(path, render):
    """The VEVENTs of an .ics file as ``render`` gives its text (rendered for the run's date), each {property: value},
    folded lines joined and parameters dropped."""
    text = re.sub(r"\r?\n[ \t]", "", render(path.read_text(encoding="utf-8")))
    found, current = [], None
    for line in text.splitlines():
        if line == "BEGIN:VEVENT":
            current = {}
        elif line == "END:VEVENT":
            found.append(current)
            current = None
        elif current is not None and ":" in line:
            name, value = line.split(":", 1)
            current[name.split(";")[0]] = value
    return found


def when(value):
    """A floating local DTSTART or DTEND, YYYYMMDDTHHMMSS, as (date, HH:MM)."""
    if not re.fullmatch(r"\d{8}T\d{6}", value):
        raise ValueError(f"not a floating local date-time: {value!r}")
    return date(int(value[:4]), int(value[4:6]), int(value[6:8])), f"{value[9:11]}:{value[11:13]}"


def busy_on(event, days):
    """The Busy times an event takes on the dates ``days``: none if cancelled or shown as free; a weekly RRULE repeats
    it on its BYDAY weekdays from its first day on."""
    if event.get("STATUS") == "CANCELLED" or event.get("TRANSP") == "TRANSPARENT":
        return []
    (first, start), (last, end) = when(event["DTSTART"]), when(event["DTEND"])
    if first != last:
        raise ValueError(f"an event over midnight is not modelled: {event.get('SUMMARY')}")
    on = [first]
    if "RRULE" in event:
        rule = dict(part.split("=") for part in event["RRULE"].split(";"))
        if rule.keys() != {"FREQ", "BYDAY"} or rule["FREQ"] != "WEEKLY":
            raise ValueError(f"only weekly rules by day are modelled: {event['RRULE']}")
        on = [d for d in days if d >= first and WEEKDAYS[d.weekday()] in rule["BYDAY"].split(",")]
    return [Busy(day=list(Day)[d.weekday()], start=start, end="24:00" if end == "00:00" else end) for d in on if d in days]


def earliest(case, names, first_day, last_day, day_start, day_end, minutes, render):
    """The answer's line: the date and times of the earliest slot of ``minutes`` everyone is free, or NONE; ``render``
    gives a calendar file's text as the run does."""
    days = [first_day + timedelta(n) for n in range((last_day - first_day).days + 1)]
    if len(days) > 7:
        raise ValueError("the student's days are weekdays of one week")
    people = [Person(name=name, busy=[b for e in events(FILES / case / f"{name}.ics", render) for b in busy_on(e, days)])
              for name in names]
    by_day = {list(Day)[d.weekday()]: d for d in days}
    gaps = free_gaps(GapsInput(people=people, days=list(by_day), day_start=day_start, day_end=day_end), None).gaps
    found = [gap for gap in gaps if gap.minutes >= minutes]
    if not found:
        return [NONE]
    gap = found[0]
    end = int(gap.start[:2]) * 60 + int(gap.start[3:]) + minutes
    return [f"{by_day[gap.day].isoformat()} {gap.start}-{end // 60:02d}:{end % 60:02d}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_slot(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        return {"correct": False, "reason": f"the answer is {lines}, not {expected}"}
    return {"correct": True, "reason": "the slot is right"}
