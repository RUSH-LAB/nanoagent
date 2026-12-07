"""The case input as the student's solver (rules.solve) takes it: the booking tool's search export read into Offers,
the request's facts into a Trip, and the solver's key written as the skill's answer lines. Every case's dates move
with the run: every request is booked on the run's date (rundate.today) and the other dates are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import Approver, Cabin, Decision, Funding, Offer, OutsideOption, Passenger, Purpose, Segment, SignOff
from contract import SignOffSubject, Trip, TripType
from rundate import day, render, today
from rules import solve
from world import airport, clock_minutes, day_number, minute_text, utc_offset

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}
WORD = {Decision.BOOK: "BOOK", Decision.FLAG_FOR_APPROVAL: "HOLD", Decision.REFUSE: "REFUSE"}


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def at(text):
    """Minutes since 1970 of a YYYY-MM-DD HH:MM."""
    return day_number(text[:10]) * 1440 + clock_minutes(text[11:])


def segment(row):
    utc = [minute_text(at(row[column]) - utc_offset(row[code])) for column, code in (("Departs", "From"), ("Arrives", "To"))]
    return Segment(row["Flight"], row["From"], row["To"], row["Departs"], row["Arrives"], *utc, minutes(row["Duration"]))


def offer(rows):
    first, out = rows[0], [segment(row) for row in rows]
    ground = [at(after.depart_utc) - at(before.arrive_utc) for before, after in zip(out, out[1:])]
    flying = sum(leg.scheduled_minutes for leg in out)
    return Offer(
        offer_id=first["Option"], carrier=first["Airline"], trip_type=TripType.ONE_WAY, cabin=CABIN[first["Cabin"]],
        fare_cents=round(float(first["Fare (USD)"]) * 100), seats_available=first["Availability"] == "Available",
        refundable=first["Fare type"] == "Refundable", stops=len(out) - 1, segments=out, layover_minutes=ground,
        stopover_nights=[False] * len(ground), flying_minutes=flying, elapsed_minutes=flying + sum(ground),
        return_segments=[], return_layover_minutes=[], return_stopover_nights=[], return_flying_minutes=0,
        return_elapsed_minutes=0)


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def read_export(case):
    """Every option of the case's search_results.csv as the run gives it (its dates rendered; one row per flight, an option's rows together)."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def signed(role, name, title, subject, terms, subject_to_policy=False):
    """A written sign-off on file."""
    return SignOff(Approver(role), name, title, SignOffSubject(subject), subject_to_policy, terms)


def trip(name, title, origin, destination, travel_date, purpose, purpose_kind, sign_offs, must_arrive_by="",
         funding="DEPARTMENT_FUNDS", sponsor="", requested_cabin="ECONOMY", preferred_airline=""):
    """A VUMC employee's one-way Trip from what the request says."""
    return Trip(
        traveller_name=name, traveller_title=title, passenger=Passenger.EMPLOYEE, accompanies="",
        origin=airport(origin), destination=airport(destination), travel_date=travel_date, return_date="",
        booking_date=dated("+0d"), must_arrive_by=must_arrive_by, purpose=purpose, purpose_kind=Purpose(purpose_kind),
        funding=Funding(funding), sponsor=sponsor, sponsor_terms=[], requested_cabin=Cabin(requested_cabin),
        preferred_airline=preferred_airline, self_paid_upgrade=Cabin.NONE, outside_option=OutsideOption.NONE,
        outside_option_detail="", sign_offs=list(sign_offs), travelling_with=[], notes=[])


def expected(case, record):
    """The answer lines: the decision, then one Offer line per offer it accepts (their order is free)."""
    key = solve(record, read_export(case), {})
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
