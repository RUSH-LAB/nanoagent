"""The ten cases' shared solver: reads a case's fares page and trip history, charges each travel day by the skill's
rules, and checks the final reply's day lines and total."""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"

FARE_ROW = re.compile(r"<tr><td>(Bus|Train|Ferry)</td><td>(\d)</td><td>\$(\d+)\.(\d\d)</td><td>\$(\d+)\.(\d\d)</td></tr>")
PEAK = re.compile(r"<li>(\d{1,2}):(\d\d) (am|pm) to (\d{1,2}):(\d\d) (am|pm)</li>")
TRANSFER = re.compile(r"starts within (\d+) minutes of the start of your first leg")
DAILY = re.compile(r"The most you will pay in one day is \$(\d+)\.(\d\d)")
WEEKLY = re.compile(r"in one week, Monday to Sunday, \$(\d+)\.(\d\d)")


def clock(hours, mins, half):
    """Minutes after midnight of a 12-hour time such as 4:30 pm."""
    return (int(hours) % 12 + (12 if half == "pm" else 0)) * 60 + int(mins)


def one(pattern, text, what):
    found = pattern.findall(text)
    if len(found) != 1:
        raise ValueError(f"the fares page states {what} {len(found)} times, not once")
    return found[0]


def rules(case, page):
    """The fares page's numbers: fares {(mode, zones): (peak, off-peak)}, peak windows, transfer minutes, caps."""
    text = (FILES / case / page).read_text(encoding="utf-8")
    fares = {(mode.lower(), int(zones)): (int(pd) * 100 + int(pc), int(od) * 100 + int(oc))
             for mode, zones, pd, pc, od, oc in FARE_ROW.findall(text)}
    windows = [(clock(*found[:3]), clock(*found[3:])) for found in PEAK.findall(text)]
    if not fares or not windows:
        raise ValueError(f"the fares page {page} has no fare table or no peak times")
    daily, weekly = one(DAILY, text, "a daily cap"), one(WEEKLY, text, "a weekly cap")
    return {"fares": fares, "windows": windows, "transfer": int(one(TRANSFER, text, "a transfer time")),
            "daily": int(daily[0]) * 100 + int(daily[1]), "weekly": int(weekly[0]) * 100 + int(weekly[1])}


def legs(case, history):
    """Every leg of the trip history: (start as a datetime, mode, zones, refunded)."""
    with open(FILES / case / history, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    return [(datetime.strptime(f"{row['Date']} {row['Time']}", "%a %d %b %Y %H:%M"), row["Mode"].lower(),
             int(row["Zones"]), row["Status"] == "Refunded") for row in rows]


def leg_fare(rule, start, mode, zones):
    peak, off_peak = rule["fares"][mode, zones]
    at = start.hour * 60 + start.minute
    in_peak = start.weekday() < 5 and any(begin <= at < end for begin, end in rule["windows"])
    return peak if in_peak else off_peak


def charges(rule, trips):
    """date -> the charge of each travel day (a date with a leg that isn't refunded), oldest first."""
    journeys = []
    for start, mode, zones, _ in sorted(trip for trip in trips if not trip[3]):
        fare = leg_fare(rule, start, mode, zones)
        if journeys and (start - journeys[-1][0]).total_seconds() <= rule["transfer"] * 60:
            journeys[-1][1] = max(journeys[-1][1], fare)
        else:
            journeys.append([start, fare])
    days = {}
    for start, fare in journeys:
        days[start.date()] = days.get(start.date(), 0) + fare
    spent, out = {}, {}
    for day in sorted(days):
        week = day.toordinal() - day.weekday()
        charge = min(days[day], rule["daily"], rule["weekly"] - spent.get(week, 0))
        spent[week] = spent.get(week, 0) + charge
        out[day] = charge
    return out


def dollars(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def expected(case, page, history):
    """The answer's lines: `YYYY-MM-DD: D.CC` per travel day, oldest first, then `Total: D.CC`."""
    days = charges(rules(case, page), legs(case, history))
    lines = [f"{day.isoformat()}: {dollars(cents)}" for day, cents in days.items()]
    return [*lines, f"Total: {dollars(sum(days.values()))}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [re.sub(r"\s*:\s*", ": ", line, count=1) for line in got]
    for line, want in zip(got, expected_lines):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "every travel day's charge and the total are right"}
