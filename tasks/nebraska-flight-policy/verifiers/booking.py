"""The case input as the student's solver (rules.solve) takes it: the booking tool's export read into Offers, the
request's facts into a Trip, and the solver's key written as the skill's answer lines. Every case's dates move with
the run: the booking day is the run's date (rundate.today) and the others are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import (Approver, Cabin, Decision, Offer, OutsideFare, Passenger, Purpose, RequestKind, Segment, SignOff,
                      SignOffSubject, TravelMode, Trip, TripRequest, TripType)
from rules import solve
from rundate import day, render, today
from world import airport, minute_text, utc_minute, utc_offset

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}
WORD = {Decision.BOOK: "BOOK", Decision.FLAG_FOR_APPROVAL: "HOLD", Decision.REFUSE: "REFUSE"}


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


def read_offers(case):
    """Every option of the case's search_results.csv as the run gives it (its dates rendered for the run's date), one
    row per flight, an option's rows together."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def trip(name, title, campus, destination, travel_date, purpose, purpose_kind, covers, sign_offs, request="SINGLE_TRIP",
         passenger="EMPLOYEE", accompanies="", must_arrive_by="", abroad=False, wants_to_book_outside=False,
         outside_fares=()):
    """A Trip from what the request says: a western-Nebraska traveller who drives to Denver to fly, booked today;
    the trip request was filed 24 days before and approved 20 days before."""
    return Trip(
        traveller_name=name, traveller_title=title, passenger=Passenger(passenger), accompanies=accompanies,
        campus=campus, origin=airport("DEN"), destination=airport(destination), destination_needs_passport=abroad,
        travel_date=travel_date, return_date="", booking_date=dated("+0d"), purpose=purpose,
        purpose_kind=Purpose(purpose_kind), must_arrive_by=must_arrive_by, requested_cabin=Cabin.ECONOMY,
        traveller_pays_upgrade=False, requested_mode=TravelMode.AIRLINE, wants_to_book_outside=wants_to_book_outside,
        outside_fares=[OutsideFare(source, flight, cents, found_on) for source, flight, cents, found_on in outside_fares],
        trip_request=TripRequest(RequestKind(request), dated("-24d"), covers),
        sign_offs=[SignOff(Approver(role), signer, SignOffSubject(subject), what, dated("-20d"))
                   for role, signer, subject, what in sign_offs])


def key(case, record):
    """The decision and the offers it accepts, any one of which is right."""
    answer = solve(record, read_offers(case), {})
    return WORD[answer["decision"]], answer["offer_ids"]


def expected(case, record):
    """One right answer: the decision, then the first accepted offer (none for a refusal)."""
    decision, offers = key(case, record)
    return [f"Decision: {decision}", *(f"Offer: {offer_id}" for offer_id in offers[:1])]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, case, record):
    decision, offers = key(case, record)
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if not lines or lines[0] != f"Decision: {decision}":
        return {"correct": False, "reason": f"first line {lines[0] if lines else None!r}, expected 'Decision: {decision}'"}
    rest = lines[1:]
    if not offers:
        return {"correct": not rest, "reason": "a refusal" if not rest else f"a refusal names no offer, but got {rest}"}
    if len(rest) != 1:
        return {"correct": False, "reason": f"expected one Offer line, got {rest}"}
    allowed = [f"Offer: {offer_id}" for offer_id in offers]
    if rest[0] not in allowed:
        return {"correct": False, "reason": f"{rest[0]!r} is not an offer the policy allows here ({', '.join(allowed)})"}
    return {"correct": True, "reason": "matches"}
