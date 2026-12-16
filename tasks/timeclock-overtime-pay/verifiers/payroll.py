"""The shared solver and check of timeclock-overtime-pay: a time clock export read as the skill reads it, each shift
rounded to quarter hours (the 7-minute rule), meal breaks over 6 hours, weekly overtime past 40 hours in each Sunday to
Saturday workweek, gross pay rounded to the cent, and the check of the final reply's answer."""

import csv
import io
import json
import re
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
HEADERS = {"name": ("Employee", "Name"), "date": ("Date",), "in": ("Clock In", "In"), "out": ("Clock Out", "Out"), "wage": ("Wage Rate", "Rate", "Hourly Rate")}


def column(row, key):
    for name in HEADERS[key]:
        if name in row:
            return (row[name] or "").strip()
    return None


def minutes(clock):
    """'8:07 AM' as minutes after midnight."""
    found = datetime.strptime(clock.strip().upper(), "%I:%M %p")
    return found.hour * 60 + found.minute


def rounded(total):
    """To the nearest quarter hour: 1 to 7 minutes past one rounds down, 8 to 14 up."""
    base, past = divmod(total, 15)
    return (base + (1 if past >= 8 else 0)) * 15


def paid_minutes(clock_in, clock_out):
    start, end = rounded(minutes(clock_in)), rounded(minutes(clock_out))
    if minutes(clock_out) < minutes(clock_in):
        end += 24 * 60
    length = end - start
    return length - 30 if length > 6 * 60 else length


def week_of(day):
    """The Sunday that starts the workweek holding ``day``."""
    return day - timedelta((day.weekday() + 1) % 7)


def payroll(case, name, render, wages=None):
    """The answer's lines for the export use-cases/files/<case>/<name> as ``render`` gives its text (dated for the
    run); ``wages`` {employee: "18.50"} when the export has no wage column."""
    text = render((FILES / case / name).read_text(encoding="utf-8-sig"))
    rows = list(csv.DictReader(io.StringIO(text, newline="")))
    worked, rate, missing = {}, {}, []
    for row in rows:
        person, when = column(row, "name"), column(row, "date")
        worked.setdefault(person, {})
        wage = column(row, "wage")
        rate[person] = Decimal((wage or wages[person]).replace("$", ""))
        if not column(row, "out"):
            missing.append(f"Missing punch: {person}, {when}")
            continue
        day = datetime.strptime(when, "%m/%d/%Y").date()
        week = worked[person].setdefault(week_of(day), 0)
        worked[person][week_of(day)] = week + paid_minutes(column(row, "in"), column(row, "out"))
    lines = []
    for person in sorted(worked):
        regular = sum(min(total, 40 * 60) for total in worked[person].values())
        extra = sum(max(total - 40 * 60, 0) for total in worked[person].values())
        hours, overtime = Decimal(regular) / 60, Decimal(extra) / 60
        pay = (hours * rate[person] + overtime * rate[person] * Decimal("1.5")).quantize(Decimal("0.01"), ROUND_HALF_UP)
        lines.append(f"{person}: {hours:.2f} regular, {overtime:.2f} overtime, ${pay:.2f}")
    return lines + missing


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_pay(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for line, want in zip(got, expected):
        if line != want:
            return {"correct": False, "reason": f"the answer says {line!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every employee's hours and pay, and every missing punch, are right"}

