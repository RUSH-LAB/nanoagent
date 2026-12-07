"""The case input as the student's solver (rules.solve) takes it: the booking tool's search export read into Offers,
the request's facts into a Trip, and the solver's key written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from contract import Authorization, Cabin, Decision, Offer, PaperKind, Segment, SignerRole, TravellerKind, Trip
from contract import TripType, UnusedTicket
from rules import solve
from world import airport, clock_minutes, day_number, minute_text, utc_offset

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CABIN = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS, "First": Cabin.FIRST}
WORD = {Decision.BOOK: "BOOK", Decision.FLAG_FOR_APPROVAL: "HOLD", Decision.REFUSE: "REFUSE"}
BOOKING_DATE = "2026-12-06"  # every request is booked today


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


def read_export(case):
    """Every option of the case's search_results.csv (one row per flight, an option's rows together)."""
    groups = {}
    with open(CASES / case / "search_results.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def signed(kind, signer_name, signer_role, signed_on, covers, delegate_name=""):
    """A written authorization on file."""
    return Authorization(PaperKind(kind), signer_name, SignerRole(signer_role), delegate_name, True, signed_on, covers)


def unused(airline, value_cents, bought_for):
    """A nonrefundable ticket the traveller holds and never flew."""
    return UnusedTicket(airline, value_cents, False, bought_for)


def trip(name, title, campus, origin, destination, depart_date, purpose, fund_source, meeting_starts_local="",
         meeting_timing_documented=False, authorizations=(), unused_tickets=()):
    """A University employee's one-way Trip from what the request says."""
    return Trip(
        traveller_name=name, traveller_title=title, traveller_kind=TravellerKind.EMPLOYEE, campus=campus,
        accompanying="", companions=[], origin=airport(origin), destination=airport(destination),
        depart_date=depart_date, return_date="", booking_date=BOOKING_DATE, purpose=purpose, fund_source=fund_source,
        sponsor_travel_terms="", union_contract_terms="", open_skies_covers_route=False,
        authorizations=list(authorizations), meeting_starts_local=meeting_starts_local,
        meeting_timing_documented=meeting_timing_documented, medical_note_on_file="",
        unused_tickets=list(unused_tickets), campus_local_policy="", interview_round=0, interview_is_final=False,
        tickets_bought_this_round=0, other_notes=[])


def expected(case, record, wish, federal):
    """The answer lines: the decision, then one Offer line per offer it accepts (their order is free). ``wish`` is
    what the traveller asks for (coach or business), ``federal`` whether a federal award pays the airfare."""
    key = solve(record, read_export(case), {"wish": wish, "federal": federal})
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
