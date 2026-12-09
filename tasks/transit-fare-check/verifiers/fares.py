"""The cases' shared solver: reads an agency's fare rules (fares.txt) and a card's trip history
(trip-history.csv) from a case's starting files, prices every tap by the skill's rules, and checks
the answer lines a run's final reply ends with."""

import csv
import json
import re
from datetime import datetime, time, timedelta
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
TAPS = {"Bus Fare": "bus", "Rail Fare": "rail"}

MONEY = r"\$(\d+)\.(\d\d)"
CLOCK = r"(\d{1,2}:\d\d [AP]M)"
BUS = re.compile(rf"^Bus: {MONEY}\s*$", re.M)
RAIL = re.compile(rf"^Rail: {MONEY}(?: \({MONEY} at peak times\))?\s*$", re.M)
PEAK = re.compile(r"^Peak times: weekdays (.+)$", re.M)
WINDOW = re.compile(rf"{CLOCK} to {CLOCK}")
TRANSFERS = re.compile(r"^Transfers: up to (\d+) within (\d+) minutes of your first tap\s*$", re.M)
DAILY = re.compile(rf"^Daily cap: {MONEY}\s*$", re.M)
WEEKLY = re.compile(rf"^Weekly cap: {MONEY} \(Monday through Sunday\)\s*$", re.M)
SERVICE = re.compile(rf"^Service day: a tap before {CLOCK} counts toward the day before\s*$", re.M)
REPEAT = re.compile(r"^Repeat taps: a second tap at the same stop within (\d+) minutes is free\s*$", re.M)
HOLIDAYS = re.compile(r"^Holidays \(off-peak fares all day\): (.+)$", re.M)


def cents(dollars, pennies):
    return int(dollars) * 100 + int(pennies)


def clock(text):
    return datetime.strptime(text, "%I:%M %p").time()


def money(amount):
    return f"{amount // 100}.{amount % 100:02d}"


def rules(case):
    """The agency's fare rules from the case's fares.txt; a rule the file leaves out is None."""
    text = (FILES / case / "fares.txt").read_text(encoding="utf-8")
    rail = RAIL.search(text)
    peak = PEAK.search(text)
    transfers = TRANSFERS.search(text)
    daily = DAILY.search(text)
    weekly = WEEKLY.search(text)
    service = SERVICE.search(text)
    repeat = REPEAT.search(text)
    holidays = HOLIDAYS.search(text)
    bus = BUS.search(text)
    windows = [(clock(start), clock(end)) for start, end in WINDOW.findall(peak[1])] if peak else []
    assert not peak or windows, "a Peak times line names no window"
    return {
        "bus": cents(*bus.groups()) if bus else None,
        "rail": cents(rail[1], rail[2]) if rail else None,
        "rail_peak": cents(rail[3], rail[4]) if rail and rail[3] else None,
        "peak": windows,
        "transfers": int(transfers[1]) if transfers else 0,
        "transfer_minutes": int(transfers[2]) if transfers else 0,
        "daily": cents(*daily.groups()) if daily else None,
        "weekly": cents(*weekly.groups()) if weekly else None,
        "service_start": clock(service[1]) if service else time(0, 0),
        "repeat_minutes": int(repeat[1]) if repeat else None,
        "holidays": {datetime.strptime(day.strip(), "%B %d, %Y").date()
                     for day in holidays[1].split(";")} if holidays else set(),
    }


def taps(case):
    """Every Bus Fare and Rail Fare row of the case's trip history, oldest first."""
    found = []
    with open(FILES / case / "trip-history.csv", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            kind = TAPS.get(row["Transaction"].strip())
            if kind is None:
                continue
            whole, _, part = row["Amount"].strip().lstrip("-").partition(".")
            found.append({
                "at": datetime.strptime(f"{row['Date'].strip()} {row['Time'].strip()}", "%m/%d/%Y %I:%M %p"),
                "kind": kind,
                "location": row["Location"],
                "charged": cents(whole, part),
            })
    found.sort(key=lambda tap: tap["at"])
    assert len({tap["at"] for tap in found}) == len(found), "two taps share a time"
    return found


def full_fare(tap, rule):
    if tap["kind"] == "bus":
        return rule["bus"]
    at = tap["at"]
    peak = (rule["rail_peak"] is not None and at.weekday() < 5 and at.date() not in rule["holidays"]
            and any(start <= at.time() < end for start, end in rule["peak"]))
    return rule["rail_peak"] if peak else rule["rail"]


def service_day(at, rule):
    return at.date() - timedelta(days=1) if at.time() < rule["service_start"] else at.date()


def price(case):
    """{service day: cents it should have cost}, and the cents the card was charged."""
    rule = rules(case)
    days, weeks = {}, {}
    previous = None
    trip = None
    charged = 0
    for tap in taps(case):
        charged += tap["charged"]
        day = service_day(tap["at"], rule)
        week = day - timedelta(days=day.weekday())
        days.setdefault(day, 0)
        weeks.setdefault(week, 0)
        if (previous is not None and rule["repeat_minutes"] is not None and tap["location"] == previous["location"]
                and tap["at"] - previous["at"] <= timedelta(minutes=rule["repeat_minutes"])):
            continue
        previous = tap
        fare = full_fare(tap, rule)
        if (trip is not None and trip["used"] < rule["transfers"]
                and tap["at"] - trip["start"] <= timedelta(minutes=rule["transfer_minutes"])):
            pay = max(0, fare - trip["highest"])
            trip["used"] += 1
            trip["highest"] = max(trip["highest"], fare)
        else:
            pay = fare
            trip = {"start": tap["at"], "used": 0, "highest": fare}
        if rule["daily"] is not None:
            pay = min(pay, rule["daily"] - days[day])
        if rule["weekly"] is not None:
            pay = min(pay, rule["weekly"] - weeks[week])
        days[day] += pay
        weeks[week] += pay
    return days, charged


def solve(case):
    """The lines inside <answer> ... </answer> for the case."""
    days, charged = price(case)
    should = sum(days.values())
    return [*(f"{day.isoformat()}: {money(amount)}" for day, amount in sorted(days.items())),
            f"Should have paid: {money(should)}", f"Charged: {money(charged)}",
            f"Refund: {money(max(0, charged - should))}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def norm(line):
    return re.sub(r"\s+", " ", line).strip()


def check(run, expected):
    """Whether the run's final reply ends with exactly the expected answer lines, whitespace aside."""
    try:
        got = answer_lines(run)
    except (OSError, ValueError, KeyError, TypeError) as error:
        return {"correct": False, "reason": f"the transcript can't be read: {error}"}
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before the line {want!r}"}
        if norm(got[index]) != norm(want):
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got) - len(expected)} extra lines, starting {got[len(expected)]!r}"}
    return {"correct": True, "reason": "every service day and total is right"}

