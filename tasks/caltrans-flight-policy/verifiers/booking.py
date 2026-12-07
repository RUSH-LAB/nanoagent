"""The case input as the student's solver (rules.solve) takes it: the booking tool's export read into Offers and the
state's contract fares, the request's facts into a Trip, and the solver's key written as the skill's answer lines.
Every case's dates move with the run: the booking day is the run's date (rundate.today) and the others count from it."""

import csv
import json
import re
from pathlib import Path

from contract import (
    Approver,
    Cabin,
    ContractFare,
    ContractFareKind,
    Decision,
    FareWish,
    Offer,
    Passenger,
    Purpose,
    Segment,
    SignOff,
    SignOffStatus,
    SignOffSubject,
    Trip,
    TripType,
)
from rules import solve
from rundate import day, render, today
from world import airport, clock_minutes, days_between

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}
CONTRACT = {"State contract (capacity-controlled)": ContractFareKind.CAPACITY_CONTROLLED,
            "State contract (YCAL)": ContractFareKind.YCAL}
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
        refundable=first["Fare type"] in CONTRACT, stops=len(out) - 1, segments=out, layover_minutes=ground,
        stopover_nights=[False] * len(ground), flying_minutes=flying, elapsed_minutes=flying + sum(ground),
        return_segments=[], return_layover_minutes=[], return_stopover_nights=[], return_flying_minutes=0,
        return_elapsed_minutes=0)


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def read_export(case):
    """The case's search_results.csv as the run gives it (its dates rendered for the run's date): every option (one row per flight, an option's rows together) and the state's
    contract fares it marks."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    offers = [offer(rows) for rows in groups.values()]
    contract = [ContractFare(rows[0]["Airline"], CONTRACT[rows[0]["Fare type"]], round(float(rows[0]["Fare (USD)"]) * 100))
                for rows in groups.values() if rows[0]["Fare type"] in CONTRACT]
    return offers, contract


def trip(case, name, title, headquarters, residence, origin, destination, region, travel_date, booking_date, purpose,
         purpose_kind, on_telework=False, must_arrive_by="", out_of_state=None):
    """A Trip from what the request says. Every request reaching the booker has the supervisor's approval of the
    trip; ``out_of_state`` is the Division of Resource and Innovation's answer (APPROVED or PENDING), if asked."""
    sign_offs = [SignOff(Approver.SUPERVISOR, "the traveller's supervisor", SignOffSubject.TRIP, SignOffStatus.APPROVED,
                         booking_date)]
    if out_of_state:
        sign_offs.append(SignOff(Approver.RESOURCE_AND_INNOVATION_DIVISION, "Division of Resource and Innovation",
                                 SignOffSubject.OUT_OF_STATE_TRIP, SignOffStatus(out_of_state), booking_date))
    return Trip(
        traveller_name=name, traveller_title=title, passenger=Passenger.EMPLOYEE, accompanies="",
        headquarters=headquarters, residence=residence, on_telework=on_telework, origin=airport(origin),
        destination=airport(destination), destination_region=region, travel_date=travel_date,
        booking_date=booking_date, purpose=purpose, purpose_kind=Purpose(purpose_kind), must_arrive_by=must_arrive_by,
        requested_cabin=Cabin.ECONOMY, requested_airline="", requested_fare=FareWish.ANY, connections_ok=False,
        plans_fixed=True, assignment_email_on_file=False, extra_seat_needed=False,
        contract_fares=read_export(case)[1], ticket_credits=[], sign_offs=sign_offs, notes=[])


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
