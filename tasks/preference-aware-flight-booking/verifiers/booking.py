"""The case input as the student's solver (rules.solve) takes it: the search export, search_results.csv (one row per
flight, an option's rows together), read into offers, and the traveller's profile from the message; the solver's
bookings written as the skill's answer lines. Every case's dates move with the run: the export is rendered for the
run's date (rundate.today)."""

import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path

from contract import SeatType, StopPreference, TimeOfDay
from rules import solve
from rundate import render, today

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
SEAT = {"Window": SeatType.WINDOW, "Aisle": SeatType.AISLE, "Middle": SeatType.MIDDLE}


@dataclass
class Profile:
    """The traveller's priorities: each preference and its weight, the three weights adding up to 100."""
    seat_preference: str
    seat_weight: int
    time_preference: str
    time_weight: int
    stops_preference: str
    stops_weight: int


@dataclass
class Traveller:
    """A profile in the types rules.solve reads."""
    seat_preference: SeatType
    seat_weight: int
    time_preference: TimeOfDay
    time_weight: int
    stops_preference: StopPreference
    stops_weight: int


@dataclass
class Choice:
    """An option of the export, with what rules.solve reads of an offer."""
    offer_id: str
    carrier: str
    fare_cents: int
    open_seats: list
    stops: int
    depart_local: str


def read_offers(case):
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [Choice(option, rows[0]["Airline"], round(float(rows[0]["Fare (USD)"]) * 100),
                   [SEAT[seat] for seat in rows[0]["Seats open"].split(", ")], len(rows) - 1, rows[0]["Departs"])
            for option, rows in groups.items()]


def key(case, profile):
    """Every right booking, as (option, seat) pairs."""
    traveller = Traveller(SeatType(profile.seat_preference), profile.seat_weight, TimeOfDay(profile.time_preference),
                          profile.time_weight, StopPreference(profile.stops_preference), profile.stops_weight)
    return [(offer_id, seat.value) for offer_id, seat in solve(traveller, read_offers(case)).correct]


def lines(offer_id, seat):
    return [f"Flight: {offer_id}", f"Seat: {seat.capitalize()}"]


def expected(case, profile):
    return lines(*key(case, profile)[0])


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, case, profile):
    allowed = [lines(*pair) for pair in key(case, profile)]
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if got not in allowed:
        return {"correct": False, "reason": f"{got} is not a right booking; the right ones are {allowed}"}
    return {"correct": True, "reason": "a right booking"}
