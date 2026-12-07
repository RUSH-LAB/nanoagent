"""The case input as the student's solver (rules.solve) takes it: the booking tool's export read into Offers, the
request's facts into a Trip, and the solver's key written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from contract import (AirlineCredit, Approval, ApprovalSubject, Cabin, Decision, Funding, Offer, Passenger, Purpose,
                      RefundableReason, Relation, Segment, Trip, TripType)
from rundate import day, render, today
from rules import solve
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
    """Every option of the case's search_results.csv as the run gives it (its dates rendered), one row per flight, an option's rows together."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def approval(name, title, relation, subject, given_on, wording, in_writing=True):
    return Approval(name, title, Relation(relation), ApprovalSubject(subject), wording, in_writing, given_on)


def trip(name, title, agency, origin, destination, travel_date, purpose, purpose_kind, approvals, cabin="ECONOMY",
         funding="STATE_FUNDS", prefers_nonstop=False, refundable_reason="NONE", airline_credits=()):
    """A Trip from what the request says: a state employee based in Atlanta, one way, booked on the run's date
    (rundate.today), every other date counted from it."""
    return Trip(
        traveller_name=name, traveller_title=title, passenger=Passenger.STATE_EMPLOYEE, is_agency_head=False,
        accompanies="", agency=agency, residence="Atlanta, GA", primary_workstation=f"{agency}, Atlanta, GA",
        origin=airport(origin), destination=airport(destination), travel_date=travel_date, return_date="",
        business_return_date="", booking_date=dated("+0d"), late_booking_explanation="", purpose=purpose,
        must_arrive_by="", purpose_kind=Purpose(purpose_kind), funding=Funding(funding), requested_cabin=Cabin(cabin),
        prefers_nonstop=prefers_nonstop, preferred_departure="", preference_reason="",
        refundable_reason=RefundableReason(refundable_reason), loyalty_airline="",
        airline_credits=[AirlineCredit(airline, cents, through, source) for airline, cents, through, source in airline_credits],
        usable_flights=[], approvals=list(approvals), notes=[])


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
