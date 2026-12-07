"""What every verifier of blackbaud-flight-policy shares: a case's search_results.csv (the booking tool's export) read
into the student's Offers, the traveller and trip as the coordinator's message gives them (the verifier's RECORD) into
the student's Trip, decided by the student's rules.solve, and the check of the final reply's answer. Every case's dates
move with the run: the booking day is the run's date (rundate.today) and the others are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import Cabin, FareRule, Offer, Segment, Trip, TripType
from rundate import day, render, today
from rules import solve
from scenarios import build
from world import minute_text, utc_minute, utc_offset

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CABIN = {"Economy": Cabin.ECONOMY, "Economy (upgradeable)": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY,
         "Business": Cabin.BUSINESS, "First": Cabin.FIRST}


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def utc(local, code):
    return minute_text(utc_minute(local) - utc_offset(code))


def segment(row):
    return Segment(row["Flight"], row["From"], row["To"], row["Departs"], row["Arrives"], utc(row["Departs"], row["From"]),
                   utc(row["Arrives"], row["To"]), minutes(row["Duration"]))


def offer(rows):
    first = rows[0]
    out = [segment(row) for row in rows]
    ground = [utc_minute(after.depart_utc) - utc_minute(before.arrive_utc) for before, after in zip(out, out[1:])]
    flying = sum(s.scheduled_minutes for s in out)
    return Offer(
        offer_id=first["Option"], carrier=first["Airline"], trip_type=TripType.ONE_WAY, cabin=CABIN[first["Cabin"]],
        fare_cents=round(float(first["Fare (USD)"]) * 100), seats_available=first["Availability"] == "Available",
        refundable=first["Refundable"] == "Yes", stops=len(out) - 1, segments=out, layover_minutes=ground,
        stopover_nights=[False] * (len(out) - 1), flying_minutes=flying, elapsed_minutes=flying + sum(ground),
        return_segments=[], return_layover_minutes=[], return_stopover_nights=[], return_flying_minutes=0,
        return_elapsed_minutes=0)


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def load(case, record):
    """The case's Trip and offers: every option of search_results.csv as the run gives it (its dates rendered for the
    run's date), one row per flight, an option's rows together
    (an upgradeable economy fare, whose Cabin reads "Economy (upgradeable)", goes into the Trip's upgradeable_fares as
    the student's record keeps it); record is what the message says."""
    groups = {}
    for row in csv.DictReader(render((FILES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    offers = [offer(rows) for rows in groups.values()]
    upgradeable = [FareRule(flight_number=rows[0]["Flight"], fare_cents=round(float(rows[0]["Fare (USD)"]) * 100))
                   for rows in groups.values() if rows[0]["Cabin"] == "Economy (upgradeable)"]
    return build(Trip, {**record, "upgradeable_fares": upgradeable}, "trip"), offers


def decide(case, record):
    """(EXPECTED, every offer id the rules accept): EXPECTED is the answer's lines with the first accepted offer."""
    trip, offers = load(case, record)
    key = solve(trip, offers, {})
    accepted = key["offer_ids"]
    return [f"Decision: {key['decision'].value}", *[f"Offer: {offer}" for offer in accepted[:1]]], accepted


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_decision(run, expected, accepted):
    """The answer must be EXPECTED's decision line and, unless refused, "Offer: <one of the accepted offers>"."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines[:1] != expected[:1]:
        return {"correct": False, "reason": f"the answer starts {lines[:1]}, not {expected[:1]}"}
    if lines[1:] not in ([[f"Offer: {offer}"] for offer in accepted] or [[]]):
        more = " or another of the cheapest" if len(accepted) > 1 else ""
        return {"correct": False, "reason": f"the answer's offer lines are {lines[1:]}, not {expected[1:]}{more}"}
    return {"correct": True, "reason": f"the answer is {lines}"}
