"""The five cases' shared solver and check (copied into tasks/sfc-travel-preapproval/verifiers/booking.py): rebuilds the
same-day itineraries from the booking tool's export (search_results.csv), applies the student's rules.preauthorizations
to the booked flights in the booked cabin with the facts the travel desk's message gives, and checks the final reply's answer.
Every case's dates move with the run: the booking day is the run's date (rundate.today) and the others are counted from it."""

import csv
import json
import re
from pathlib import Path

from rules import bag_allowance, preauthorizations
from rundate import day, render, today
from world import CABINS

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CABIN_OF = {"Economy": "economy", "Premium Economy": "premium_economy", "Business": "business", "First": "first"}
# The skill's name for each of the student's pre-authorization codes.
NAMES = {
    "COST_OVER_DOMESTIC_750": "domestic fare over $750",
    "COST_OVER_INTL_1500": "international fare over $1,500",
    "BOOKED_LT_14_DAYS": "booked fewer than 14 days ahead",
    "BOOKED_GT_365_DAYS": "booked more than 365 days ahead",
    "ABOVE_LOW_FARE_BAND_200": "more than $200 over the lowest logical fare",
    "NON_ECONOMY_CABIN": "cabin above economy",
    "TWO_PLUS_CONNECTIONS": "two or more connections",
}


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def read_world(case, airports):
    """(the student's world, built from the export, and option id -> (itinerary, cabin)). ``airports``: each endpoint's
    record, as the student's airports.json gives it. The export is read as the run gives it, its dates rendered."""
    options = {}
    for row in csv.DictReader(render((FILES / case / "search_results.csv").read_text(encoding="utf-8-sig"), today).splitlines()):
        if row["Availability"] != "Available":
            continue
        option = options.setdefault(row["Option"], {"cabin": CABIN_OF[row["Cabin"]],
                                                    "fare": round(float(row["Fare (USD)"]) * 100), "flights": []})
        option["flights"].append((row["Flight"], row["From"], row["To"], row["Departs"].replace(" ", "T")))
    segments, itineraries, chosen = {}, {}, {}
    for option_id, option in options.items():
        ids = []
        for flight, origin, destination, departs in option["flights"]:
            segment_id = f"{flight}@{departs}"
            segments[segment_id] = {"segment_id": segment_id, "origin": origin, "destination": destination,
                                    "depart_local": departs}
            ids.append(segment_id)
        key = "+".join(ids)
        itinerary = itineraries.setdefault(key, {"itinerary_id": key, "segment_ids": ids, "connections": len(ids) - 1,
                                                 "fares_cents": dict.fromkeys(CABINS)})
        itinerary["fares_cents"][option["cabin"]] = option["fare"]
        chosen[option_id] = (itinerary, option["cabin"])
    return {"airports": airports, "segments": segments, "itineraries": itineraries}, chosen


def solve(case, facts):
    """``Pre-approval: <name>`` for each pre-authorization the booked option needs, in the skill's order (``none`` when
    none), then the reimbursable checked bags."""
    world, options = read_world(case, facts["airports"])
    booked = [options[o] for o in options
              if [segment.split("@")[0] for segment in options[o][0]["segment_ids"]] == facts["booked_flights"]
              and options[o][1] == facts["booked_cabin"]]
    if len(booked) != 1:
        raise ValueError(f"{len(booked)} options are the booked flights in the booked cabin")
    itinerary, cabin = booked[0]
    codes = preauthorizations(world, facts, itinerary, cabin)
    bags = {"zero": 0, "one": 1}[bag_allowance(facts["checked_bags"])]
    return [*(f"Pre-approval: {NAMES[code]}" for code in codes), *(["Pre-approval: none"] if not codes else []),
            f"Reimbursable checked bags: {bags}"]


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
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}"}
    return {"correct": True, "reason": "every pre-approval the booking needs, and the bags"}
