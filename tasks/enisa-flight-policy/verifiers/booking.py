"""What every enisa-flight-policy verifier shares: a case's search_results.csv (the booking tool's export) read into the
student's Offers, the traveller and mission as the coordinator's message gives them (the verifier's RECORD) into the
student's Trip, decided by the student's rules.solve, and the check of the final reply's answer."""

import csv
import json
import re
from pathlib import Path

from contract import Cabin, Offer, Segment, Trip, TripType
from rules import solve
from scenarios import build
from world import minute_text, utc_minute, utc_offset

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}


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
        fare_cents=round(float(first["Fare (EUR)"]) * 100), seats_available=first["Availability"] == "Available",
        refundable=first["Refundable"] == "Yes", stops=len(out) - 1, segments=out, layover_minutes=ground,
        stopover_nights=[False] * (len(out) - 1), flying_minutes=flying, elapsed_minutes=flying + sum(ground),
        return_segments=[], return_layover_minutes=[], return_stopover_nights=[], return_flying_minutes=0,
        return_elapsed_minutes=0)


def load(case, record):
    """The case's Trip and offers: every option of search_results.csv, one row per flight, an option's rows together;
    record is what the message says."""
    groups = {}
    with open(FILES / case / "search_results.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            groups.setdefault(row["Option"], []).append(row)
    return build(Trip, record, "trip"), [offer(rows) for rows in groups.values()]


def decide(case, record):
    """(EXPECTED, every offer id the rules accept): EXPECTED is the answer's lines with the first accepted offer."""
    trip, offers = load(case, record)
    key = solve(trip, offers, {})
    accepted = key["offer_ids"]
    word = {"BOOK": "BOOK", "REFUSE": "REFUSE", "FLAG_FOR_APPROVAL": "HOLD"}[key["decision"].value]
    return [f"Decision: {word}", *[f"Offer: {offer}" for offer in accepted[:1]]], accepted


def answer_lines(run):
    """The nonblank lines, whitespace-collapsed, of the last <answer> ... </answer> block of the final reply."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_decision(run, expected, accepted):
    """The answer must be EXPECTED's decision line and, unless refused, "Offer: <one of the accepted offers>"."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines[:1] != expected[:1]:
        return {"correct": False, "reason": f"the answer starts {lines[:1]}, not {expected[:1]}"}
    if lines[1:] not in ([[f"Offer: {offer}"] for offer in accepted] or [[]]):
        more = " or another accepted offer" if len(accepted) > 1 else ""
        return {"correct": False, "reason": f"the answer's offer lines are {lines[1:]}, not {expected[1:]}{more}"}
    return {"correct": True, "reason": f"the answer is {lines}"}
