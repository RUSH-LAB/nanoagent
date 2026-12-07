"""The case input as the student's oracle (rules.oracle) takes it: the booking tool's export read into the student's
world (segments and itineraries), the request's facts into a scenario, and the audit written as the skill's lines.
Every case's dates move with the run: they are counted from the run's date (rundate.today)."""

import csv
import json
import re
from pathlib import Path

from rules import oracle
from rundate import day, render, today
from world import day_number

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
LABELS = {
    "CABIN_ABOVE_ENTITLEMENT": "cabin above entitlement",
    "ROUTE_EXCEEDS_TIME_LIMIT": "route exceeds time limit",
    "ROUTE_NOT_LEAST_COSTLY": "route not least costly",
    "LATE_ARRANGEMENT": "late arrangement",
    "LATE_REQUEST_ABOVE_ECONOMY": "late request above economy",
}


def local_minute(text):
    """Minutes since 1970 of a local time `YYYY-MM-DD HH:MM`, for times at one airport."""
    date, clock = text.split(" ")
    hours, minutes = clock.split(":")
    return day_number(date) * 1440 + int(hours) * 60 + int(minutes)


def duration(text):
    hours, minutes = re.fullmatch(r"(\d+)h (\d+)m", text).groups()
    return int(hours) * 60 + int(minutes)


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: today)."""
    return day(steps, today).isoformat()


def read_world(case):
    """The student's world from the case's search_results.csv: one row per flight of an option, the same flights
    offered once per cabin. An itinerary is a sequence of flights; its layovers are the ground time at each
    connecting airport and its elapsed time is its flying plus its layovers. The export is read as the run gives it,
    its dates rendered for the run's date."""
    options = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        options.setdefault(row["Option"], []).append(row)
    segments, itineraries = {}, {}
    for rows in options.values():
        key = " / ".join(row["Flight"] for row in rows)
        for row in rows:
            segments[f"{row['Flight']} {row['Departs']}"] = {
                "flight": row["Flight"], "origin": row["From"], "destination": row["To"],
                "depart_local": row["Departs"].replace(" ", "T"), "arrive_local": row["Arrives"].replace(" ", "T"),
                "in_air_minutes": duration(row["Duration"])}
        layovers = [local_minute(after["Departs"]) - local_minute(before["Arrives"]) for before, after in zip(rows, rows[1:])]
        itinerary = itineraries.setdefault(key, {
            "itinerary_id": key, "segment_ids": [f"{row['Flight']} {row['Departs']}" for row in rows],
            "layover_minutes": layovers,
            "total_elapsed_minutes": sum(duration(row["Duration"]) for row in rows) + sum(layovers),
            "fares_cents": {"economy": None, "premium_economy": None, "business": None, "first": None}})
        itinerary["fares_cents"][rows[0]["Cabin"].lower()] = round(float(rows[0]["Fare (USD)"]) * 100)
    return {"segments": segments, "itineraries": itineraries}


def scenario(category, purpose, origin, destination, departure, request, booking, flights, cabin):
    """The request's facts as the student's scenario: dates YYYY-MM-DD, the proposed flights in order."""
    return {"scenario": "", "traveler_category": category, "trip_purpose": purpose, "origin": origin,
            "destination": destination, "departure_date": departure, "request_date": request, "booking_date": booking,
            "proposed_itinerary_id": " / ".join(flights), "proposed_cabin": cabin}


def expected(case, facts):
    audit = oracle(read_world(case), facts)
    return ([f"Entitled cabin: {audit['entitled_cabin']}"] + [f"Violation: {LABELS[v]}" for v in audit["violations"]]
            + [f"Compliant: {'yes' if audit['compliant'] else 'no'}"])


def check_answer(run, expected_lines):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected_lines):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected_lines):]}"}
    return {"correct": True, "reason": "every line is right"}
