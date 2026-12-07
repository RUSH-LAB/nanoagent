"""The case input as the student's solver (rules.solve) takes it: the booking tool's export read into Offers, the
request's facts into a Trip, and the solver's key written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from contract import Cabin, Colleague, Decision, Offer, Passenger, Purpose, Segment, Trip, TripType
from rules import solve
from world import airport, minute_text, utc_minute, utc_offset

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}
WORD = {Decision.BOOK: "BOOK", Decision.FLAG_FOR_APPROVAL: "HOLD", Decision.REFUSE: "REFUSE"}
# The skill's fact: United Airlines is the airline with Hill-Rom's negotiated rates.
PREFERRED = ["United Airlines"]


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
        cabin=CABIN[first["Cabin"]], fare_cents=round(float(first["Fare (USD)"]) * 100),
        seats_available=first["Availability"] == "Available", refundable=first["Refundable"] == "Yes",
        stops=len(out) - 1, segments=out, layover_minutes=ground(out), stopover_nights=[False] * (len(out) - 1),
        flying_minutes=sum(s.scheduled_minutes for s in out), elapsed_minutes=elapsed(out), return_segments=back,
        return_layover_minutes=ground(back), return_stopover_nights=[False] * max(len(back) - 1, 0),
        return_flying_minutes=sum(s.scheduled_minutes for s in back), return_elapsed_minutes=elapsed(back))


def read_offers(case):
    """Every option of the case's search_results.csv, one row per flight, an option's rows together."""
    groups = {}
    with open(CASES / case / "search_results.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def trip(name, title, origin, destination, travel_date, purpose, purpose_kind, cabin, return_date="", elt_member=False,
         prefers_nonstop=False, requested_refundable=False, requested_airline="", requested_airline_why="",
         colleagues=()):
    """A Trip from what the request says: a US employee, booked ahead of the trip, with no sign-off needed (every case
    stays within North America)."""
    return Trip(
        traveller_name=name, traveller_title=title, elt_member=elt_member, passenger=Passenger.EMPLOYEE, accompanies="",
        home_country="US", elt_representative="", supervisor="", origin=airport(origin), destination=airport(destination),
        travel_date=travel_date, return_date=return_date, booking_date="2026-11-24", purpose=purpose,
        purpose_kind=Purpose(purpose_kind), requested_cabin=Cabin(cabin), prefers_nonstop=prefers_nonstop,
        requested_refundable=requested_refundable, requested_airline=requested_airline,
        requested_airline_why=requested_airline_why, preferred_airlines=PREFERRED, companion_business_purpose="",
        approvals=[], colleagues=[Colleague(n, t, elt, flights) for n, t, elt, flights in colleagues], notes=[])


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
