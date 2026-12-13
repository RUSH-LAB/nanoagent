"""California overtime pay for one pay period, from a time clock's punch report and the payroll roster, as SKILL.md states it."""

import csv
import json
import re
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def punches(path):
    """{employee id: [(time, "In" or "Out"), ...] in time order} and the pay period's first and last day."""
    lines = path.read_text(encoding="utf-8").splitlines()
    period = re.search(r"Pay period: (\S+) - (\S+)", "\n".join(lines))
    first, last = (datetime.strptime(day, "%m/%d/%Y") for day in period.groups())
    header = next(index for index, line in enumerate(lines) if line.startswith("Employee ID,"))
    found = {}
    for row in csv.DictReader(lines[header:]):
        moment = datetime.strptime(f"{row['Date']} {row['Time']}", "%m/%d/%Y %I:%M %p")
        found.setdefault(row["Employee ID"], []).append((moment, row["Punch"]))
    return {key: sorted(value) for key, value in found.items()}, first, last


def roster(path):
    """[(employee id, "First Last", hourly rate)] of every hourly employee; salaried (exempt) staff are left out."""
    with path.open(encoding="utf-8", newline="") as file:
        return [(row["Employee ID"], f"{row['First Name']} {row['Last Name']}", Fraction(row["Pay Rate"]))
                for row in csv.DictReader(file) if row["Pay Type"] == "Hourly"]


def minutes_by_day(times):
    """{calendar day: minutes worked}, each In paired with the next Out, a shift crossing midnight split there."""
    worked = {}
    for (start, kind_in), (end, kind_out) in zip(times[::2], times[1::2]):
        assert (kind_in, kind_out) == ("In", "Out") and end > start, (start, end)
        while start < end:
            midnight = datetime(start.year, start.month, start.day) + timedelta(days=1)
            stop = min(end, midnight)
            worked[start.date()] = worked.get(start.date(), 0) + int((stop - start).total_seconds()) // 60
            start = stop
    assert len(times) % 2 == 0, times
    return worked


def split(worked, first, last, week_start):
    """Regular, overtime and double-time minutes over the period's workweeks."""
    regular = overtime = double = 0
    day = first.date()
    assert DAYS[day.weekday()] == week_start, (day, week_start)
    while day <= last.date():
        week = [day + timedelta(days=offset) for offset in range(7)]
        all_seven = all(worked.get(each, 0) > 0 for each in week)
        week_regular = 0
        for index, each in enumerate(week):
            minutes = worked.get(each, 0)
            if index == 6 and all_seven:
                overtime += min(minutes, 480)
                double += max(minutes - 480, 0)
                continue
            straight = min(minutes, 480)
            room = max(2400 - week_regular, 0)
            week_regular += min(straight, room)
            overtime += straight - min(straight, room) + min(max(minutes - 480, 0), 240)
            double += max(minutes - 720, 0)
        regular += week_regular
        day += timedelta(days=7)
    return regular, overtime, double


def clock(minutes):
    return f"{minutes // 60}:{minutes % 60:02d}"


def cents(amount):
    return (Decimal(amount.numerator) / Decimal(amount.denominator)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def expected(case, week_start="Sunday"):
    """The answer's lines for case NNN, whose files are punches.csv and employees.csv; the workweek starts on week_start."""
    times, first, last = punches(FILES / case / "punches.csv")
    staff = roster(FILES / case / "employees.csv")
    lines, total = [], Decimal(0)
    for key, name, rate in sorted(staff, key=lambda person: person[1]):
        regular, overtime, double = split(minutes_by_day(times.get(key, [])), first, last, week_start)
        gross = cents(rate * (regular + Fraction(3, 2) * overtime + 2 * double) / 60)
        total += gross
        lines.append(f"{name}: regular {clock(regular)}, overtime {clock(overtime)}, double time {clock(double)}, gross ${gross}")
    return lines + [f"Total: ${total}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {lines[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every employee's hours and pay and the total are right"}
