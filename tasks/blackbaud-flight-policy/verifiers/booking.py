"""What every verifier of a handbook flight-policy task shares (copied into tasks/<task>/verifiers/booking.py):
a case's trip.json and offers.json, with what the traveller's request says (the verifier's facts), turned into the
student's contract types, decided by the student's rules.solve, and the check of the final reply's answer."""

import json
import re
from pathlib import Path

from contract import FareRule, Offer, Trip
from rules import solve
from scenarios import build

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def load(case, facts):
    """The case's Trip and offers: trip.json is the travel system's record, offers.json the search as the booking
    tool lists it (its `upgradeable` flag is the airline's fare rule, which the student's record keeps as
    upgradeable_fares); facts are what the request asks for: requested_cabin, wants_upgradeable_fare, loyalty_airline."""
    record = json.loads((FILES / case / "trip.json").read_text(encoding="utf-8"))
    listed = json.loads((FILES / case / "offers.json").read_text(encoding="utf-8"))
    offers = [build(Offer, {key: value for key, value in offer.items() if key != "upgradeable"}, "offer") for offer in listed]
    upgradeable = [FareRule(flight_number=offer.segments[0].flight_number, fare_cents=offer.fare_cents)
                   for offer, plain in zip(offers, listed) if plain["upgradeable"]]
    record = {**record, **facts, "upgradeable_fares": upgradeable,
              "origin": record["origin"]["code"], "destination": record["destination"]["code"]}
    return build(Trip, record, "trip"), offers


def decide(case, facts):
    """(EXPECTED, every offer id the rules accept): EXPECTED is the answer's lines with the first accepted offer."""
    trip, offers = load(case, facts)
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
