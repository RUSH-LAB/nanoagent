"""The case input as the student's solver (rules.solve) takes it: the booking tool's export read into Offers, the
request's facts into a Trip, and the solver's key written as the skill's answer lines. Every case's dates move with the
run: the booking day is the run's date (rundate.today) and the others are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import (Approver, Cabin, Decision, Offer, OrganizationKind, Purpose, Segment, SignOff, SignOffSubject,
                      TravellerRole, Trip, TripType)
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


def ground(segments):
    return [utc_minute(after.depart_utc) - utc_minute(before.arrive_utc) for before, after in zip(segments, segments[1:])]


def elapsed(segments):
    return utc_minute(segments[-1].arrive_utc) - utc_minute(segments[0].depart_utc) if segments else 0


def offer(rows):
    first = rows[0]
    out = [segment(row) for row in rows if row["Direction"] == "Outbound"]
    back = [segment(row) for row in rows if row["Direction"] == "Return"]
    return Offer(
        offer_id=first["Option"], carrier=first["Airline"], trip_type=TripType.ROUND_TRIP if back else TripType.ONE_WAY,
        cabin=CABIN[first["Cabin"]], fare_cents=round(float(first["Fare (CAD)"]) * 100),
        seats_available=first["Availability"] == "Available", refundable=first["Refundable"] == "Yes",
        stops=len(out) - 1, segments=out, layover_minutes=ground(out), stopover_nights=[False] * (len(out) - 1),
        flying_minutes=sum(s.scheduled_minutes for s in out), elapsed_minutes=elapsed(out), return_segments=back,
        return_layover_minutes=ground(back), return_stopover_nights=[False] * max(len(back) - 1, 0),
        return_flying_minutes=sum(s.scheduled_minutes for s in back), return_elapsed_minutes=elapsed(back))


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


def sign_off(role, name, title, subject, acting_for="NONE", covers=""):
    return SignOff(Approver(role), name, title, SignOffSubject(subject), Approver(acting_for), covers)


def trip(name, title, role, organization, kind, origin, destination, travel_date, business_starts, purpose,
         purpose_kind, cabin, sign_offs=(), contract_covers_travel_costs=False, security_review_done=False):
    """A Trip from what the request says: a Toronto-based traveller flying one way, booked today,
    with no special status, airline, flight or changeable-fare wish, and no health need."""
    return Trip(
        traveller_name=name, traveller_title=title, traveller_role=TravellerRole(role), organization=organization,
        organization_kind=OrganizationKind(kind), special_status_granted_on="",
        contract_covers_travel_costs=contract_covers_travel_costs, home_city="Toronto", workplace_city="Toronto",
        origin=airport(origin), destination=airport(destination), travel_date=travel_date, return_date="",
        booking_date=dated("+0d"), business_starts=business_starts, purpose=purpose, purpose_kind=Purpose(purpose_kind),
        requested_cabin=Cabin(cabin), requested_airline="", requested_flight="", wants_changeable_fare=False,
        schedule_often_changes=False, health_need_on_file="", security_review_done=security_review_done,
        sign_offs=list(sign_offs), travelling_with=[])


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
