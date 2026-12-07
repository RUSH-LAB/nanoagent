"""The case input as the student's solver (rules.solve) takes it: the booking tool's export, search_results.csv,
read into Offers, the facts the coordinator's message states into a Trip, and the solver's key written as the skill's
answer lines. Every case's dates move with the run: the booking day is the run's date (rundate.today) and the others
are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import Cabin, Offer, Segment, Trip, TripType
from rules import solve
from rundate import day, formatted, render, today
from scenarios import build
from world import clock_minutes, day_number

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CURRENCY = "USD"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def at(text):
    """Minutes of a local YYYY-MM-DD HH:MM, for ground time at one airport."""
    return day_number(text[:10]) * 1440 + clock_minutes(text[11:])


def offer(rows):
    first = rows[0]
    out = [Segment(row["Flight"], row["From"], row["To"], row["Departs"], row["Arrives"], "", "", minutes(row["Duration"]))
           for row in rows]
    ground = [at(after.depart_local) - at(before.arrive_local) for before, after in zip(out, out[1:])]
    flying = sum(s.scheduled_minutes for s in out)
    return Offer(
        offer_id=first["Option"], carrier=first["Airline"], trip_type=TripType.ONE_WAY, cabin=CABIN[first["Cabin"]],
        fare_cents=round(float(first[f"Fare ({CURRENCY})"]) * 100), seats_available=first["Availability"] == "Available",
        refundable=first["Refundable"] == "Yes", stops=len(out) - 1, segments=out, layover_minutes=ground,
        stopover_nights=[False] * (len(out) - 1), flying_minutes=flying, elapsed_minutes=flying + sum(ground),
        return_segments=[], return_layover_minutes=[], return_stopover_nights=[], return_flying_minutes=0,
        return_elapsed_minutes=0)


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def spoken(steps, form):
    """That date as the message words it, in a placeholder's ``form`` ("%B %-d": December 10)."""
    return formatted(day(steps, today), form)


def read_offers(case):
    """Every option of the case's search_results.csv as the run gives it (its dates rendered for the run's date), one
    row per flight, an option's rows together."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def decide(case, record, hidden):
    """(EXPECTED, every offer id the rules accept): EXPECTED is the answer's lines with the first accepted offer.
    record is the Trip as plain JSON, airports by code; hidden is what the message says that the Trip has no field
    for (the student's answer_key_inputs: a federal award, how the traveller's reason reads)."""
    key = solve(build(Trip, record, "trip"), read_offers(case), hidden)
    accepted = key["offer_ids"]
    return [f"Decision: {key['decision'].value}", *[f"Offer: {offer_id}" for offer_id in accepted[:1]]], accepted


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
        more = " or another offer the rules accept" if len(accepted) > 1 else ""
        return {"correct": False, "reason": f"the answer's offer lines are {lines[1:]}, not {expected[1:]}{more}"}
    return {"correct": True, "reason": f"the answer is {lines}"}
