"""The case input as the student's solver (rules.solve) takes it: Concur's search export read into Offers (and the
route's State Travel Management Program contract airline it marks), the request's facts into a Trip, and the
solver's key written as the skill's answer lines. Every case's dates move with the run: the booking day is the run's
date (rundate.today) and the others are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import (
    Approver,
    Cabin,
    Channel,
    Decision,
    Funding,
    Offer,
    Passenger,
    Purpose,
    Segment,
    SignOff,
    SignOffSubject,
    Trip,
    TripType,
)
from rundate import day, render, today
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


def offer(rows):
    first = rows[0]
    out = [Segment(row["Flight"], row["From"], row["To"], row["Departs"], row["Arrives"], "", "", minutes(row["Duration"]))
           for row in rows]
    ground = [at(after.depart_local) - at(before.arrive_local) for before, after in zip(out, out[1:])]
    flying = sum(segment.scheduled_minutes for segment in out)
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
    """The case's search_results.csv as the run gives it (its dates rendered): every option (one row per flight, an option's rows together), and the
    airline whose fares it marks as the STMP contract's (empty when it marks none)."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    contract = {rows[0]["Airline"] for rows in groups.values() if rows[0]["Contract"] == "STMP contract"}
    return [offer(rows) for rows in groups.values()], "".join(contract)


def trip(case, name, title, origin, destination, travel_date, booking_date, must_arrive_by, purpose, purpose_kind,
         funding, department_head, requested_cabin="ECONOMY", premium_cabin_reason="", students_recruited_from=""):
    """A Trip from what the request says. Every request reaching the booker has its Concur travel request approved
    by the department head (``department_head``: their name and title), submitted ten days before booking."""
    return Trip(
        traveller_name=name, traveller_title=title, passenger=Passenger.EMPLOYEE, accompanies="",
        origin=airport(origin), destination=airport(destination), travel_date=travel_date, booking_date=booking_date,
        must_arrive_by=must_arrive_by, purpose=purpose, purpose_kind=Purpose(purpose_kind),
        students_recruited_from=students_recruited_from, funding=Funding(funding),
        state_contract_airline=read_export(case)[1], booking_channel=Channel.CONCUR_OR_CTP,
        requested_cabin=Cabin(requested_cabin), wants_refundable=False, premium_cabin_reason=premium_cabin_reason,
        medical_note_with_hr=False, travel_request_submitted=booking_date,
        sign_offs=[SignOff(Approver.DEPARTMENT_HEAD, department_head, SignOffSubject.TRAVEL_REQUEST)],
        informed_of_trip=[])


def expected(case, record):
    """The answer lines: the decision, then one Offer line per offer it names (their order is free)."""
    key = solve(record, read_export(case)[0], {})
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
