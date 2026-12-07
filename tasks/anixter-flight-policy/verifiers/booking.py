"""The case input as the student's solver (rules.solve) takes it: the booking tool's export read into Offers, the
request's facts into a Trip, and the solver's key written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from contract import Approval, ApprovalSubject, Cabin, Decision, ExtraDays, Offer, Passenger, Purpose, Segment, Trip, TripType
from rules import solve
from world import airport, clock_minutes, days_between

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}
WORD = {Decision.BOOK: "BOOK", Decision.FLAG_FOR_APPROVAL: "HOLD", Decision.REFUSE: "REFUSE"}


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def at(text):
    """Minutes since 1970 of a local YYYY-MM-DD HH:MM, for ground time at one airport."""
    return days_between("1970-01-01", text[:10]) * 1440 + clock_minutes(text[11:])


def segment(row):
    return Segment(row["Flight"], row["From"], row["To"], row["Departs"], row["Arrives"], "", "", minutes(row["Duration"]))


def ground(segments):
    return [at(after.depart_local) - at(before.arrive_local) for before, after in zip(segments, segments[1:])]


def offer(rows):
    first = rows[0]
    out = [segment(row) for row in rows if row["Direction"] == "Outbound"]
    back = [segment(row) for row in rows if row["Direction"] == "Return"]
    flying, back_flying = sum(s.scheduled_minutes for s in out), sum(s.scheduled_minutes for s in back)
    return Offer(
        offer_id=first["Option"], carrier=first["Airline"], trip_type=TripType.ROUND_TRIP if back else TripType.ONE_WAY,
        cabin=CABIN[first["Cabin"]], fare_cents=round(float(first["Fare (USD)"]) * 100),
        seats_available=first["Availability"] == "Available", refundable=first["Refundable"] == "Yes",
        stops=len(out) - 1, segments=out, layover_minutes=ground(out), stopover_nights=[False] * (len(out) - 1),
        flying_minutes=flying, elapsed_minutes=flying + sum(ground(out)), return_segments=back,
        return_layover_minutes=ground(back), return_stopover_nights=[False] * max(len(back) - 1, 0),
        return_flying_minutes=back_flying, return_elapsed_minutes=back_flying + sum(ground(back)))


def read_offers(case):
    """Every option of the case's search_results.csv, one row per flight, an option's rows together."""
    groups = {}
    with open(CASES / case / "search_results.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def approval(name, title, reports_to, subject, given_on):
    return Approval(name, title, reports_to, ApprovalSubject(subject), True, given_on)


def trip(name, title, reports_to, origin, destination, travel_date, booking_date, purpose, purpose_kind, cabin,
         home_country="US", passenger="EMPLOYEE", accompanies="", non_employee_reason="", return_date="",
         business_return_date="", extra_days="NONE", extra_days_cost_cents=0, preferred_airlines=(), approvals=()):
    """A Trip from what the request says; every request reaching the booker has the supervisor's OK for the trip."""
    return Trip(
        traveller_name=name, traveller_title=title, traveller_reports_to=reports_to, passenger=Passenger(passenger),
        accompanies=accompanies, employing_company="", home_country=home_country, origin=airport(origin),
        destination=airport(destination), travel_date=travel_date, return_date=return_date,
        business_return_date=business_return_date, extra_days=ExtraDays(extra_days),
        extra_days_cost_cents=extra_days_cost_cents, booking_date=booking_date, purpose=purpose,
        purpose_kind=Purpose(purpose_kind), trip_authorized_by="the traveller's supervisor", requested_cabin=Cabin(cabin),
        requested_airline="", requested_airline_why="", requested_ticket_to="", customer_cabin=Cabin.NONE,
        preferred_airlines=list(preferred_airlines), non_employee_reason=non_employee_reason,
        approvals=list(approvals), notes=[])


def expected(case, record):
    """The answer lines: the decision, then one Offer line per offer it names (their order is free)."""
    key = solve(record, read_offers(case), {})
    return [f"Decision: {WORD[key['decision']]}", *(f"Offer: {offer_id}" for offer_id in key["offer_ids"])]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if not lines or lines[0] != expected_lines[0]:
        return {"correct": False, "reason": f"first line {lines[0] if lines else None!r}, expected {expected_lines[0]!r}"}
    got, want = lines[1:], expected_lines[1:]
    if len(set(got)) != len(got):
        return {"correct": False, "reason": f"an Offer line is repeated: {got}"}
    if set(got) != set(want):
        return {"correct": False, "reason": f"offer lines {sorted(got)}, expected {sorted(want)}"}
    return {"correct": True, "reason": "matches"}
