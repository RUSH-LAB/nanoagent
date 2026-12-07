"""What every defra-flight-policy verifier shares (copied into tasks/defra-flight-policy/verifiers/booking.py): a case's
trip.json (the travel system's record) and offers.json (the booking tool's search), with what the traveller's request
says (the verifier's facts), turned into the student's contract types, decided by the student's rules.solve, and the
check of the final reply's answer."""

import json
import re
from pathlib import Path

from contract import Offer, Trip
from rules import solve
from scenarios import build

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def load(case, facts):
    """The case's Trip and offers. facts are what the request says: requested_cabin, straight_to_work, date_fixed,
    feels_unsafe, manager_reachable."""
    record = json.loads((FILES / case / "trip.json").read_text(encoding="utf-8"))
    listed = json.loads((FILES / case / "offers.json").read_text(encoding="utf-8"))
    record = {**record, **facts, "origin": record["origin"]["code"], "destination": record["destination"]["code"]}
    return build(Trip, record, "trip"), [build(Offer, offer, "offer") for offer in listed]


def decide(case, facts):
    """(EXPECTED, every offer id the rules accept): EXPECTED is the answer's lines with the first accepted offer."""
    trip, offers = load(case, facts)
    key = solve(trip, offers, {})
    accepted = key["offer_ids"]
    word = {"BOOK": "book", "REFUSE": "refuse", "FLAG_FOR_APPROVAL": "hold"}[key["decision"].value]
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
