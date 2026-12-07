"""The case input as the student's solver (rules.solve) takes it: the booking tool's export read into Offers, the
request's facts into a Trip, and the solver's key written as the skill's answer lines. Every case's dates move with the run: the booking day is the run's date (rundate.today) and the
others are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import (Approver, Cabin, Decision, LeaveTiming, Offer, Passenger, Purpose, Segment, SignOff,
                      SignOffSubject, Trip, TripType)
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
    return Offer(
        offer_id=first["Option"], carrier=first["Airline"], trip_type=TripType.ONE_WAY, cabin=CABIN[first["Cabin"]],
        fare_cents=round(float(first["Fare (NOK)"]) * 100), seats_available=first["Availability"] == "Available",
        refundable=first["Refundable"] == "Yes", stops=len(out) - 1, segments=out, layover_minutes=ground,
        stopover_nights=[False] * len(ground), flying_minutes=sum(s.scheduled_minutes for s in out),
        elapsed_minutes=utc_minute(out[-1].arrive_utc) - utc_minute(out[0].depart_utc), return_segments=[],
        return_layover_minutes=[], return_stopover_nights=[], return_flying_minutes=0, return_elapsed_minutes=0)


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


def trip(origin, destination, travel_date, booking_date, purpose_kind, cabin, passenger="STAFF_MEMBER",
         travel_authority=True, exemption="NONE", exemption_pending=False, leave_attached="NONE", usual_travel_date="",
         goes_to=""):
    """A Trip from what the request says: who flies and why, the cabin asked for, and the sign-offs on file (the
    trip's travel authority form, and a Director General exemption for the cabin given, if any). Names, titles and
    wording are not facts the rules read."""
    sign_offs = [SignOff(Approver.ASSISTANT_DIRECTOR_GENERAL, "", SignOffSubject.TRAVEL_AUTHORITY, Cabin.NONE)][:travel_authority]
    if exemption != "NONE":
        sign_offs.append(SignOff(Approver.DIRECTOR_GENERAL, "", SignOffSubject.CABIN_EXEMPTION, Cabin(exemption)))
    return Trip(
        traveller_name="", traveller_title="", passenger=Passenger(passenger), goes_to=goes_to, based_in="",
        origin=airport(origin), destination=airport(destination), travel_date=travel_date, booking_date=booking_date,
        purpose="", purpose_kind=Purpose(purpose_kind), engagement_starts="", requested_cabin=Cabin(cabin),
        requested_connection="", leave_attached=LeaveTiming(leave_attached), usual_travel_date=usual_travel_date,
        medical_certificate_on_file=False, staff_ill_on_duty=False, exemption_pending=exemption_pending,
        sign_offs=sign_offs)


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
