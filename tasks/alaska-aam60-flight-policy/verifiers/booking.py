"""What every alaska-aam60-flight-policy verifier shares: the trip built as the case's prompt states it, the offers of
its search_results.csv (the booking tool's export), the student's answer key (rules.solve) run on them, and the
reply's Decision and Option lines checked against every option the key accepts. Every case's dates move with the run:
the booking day is the run's date (rundate.today) and the others are counted from it."""

import csv
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

import rules
from contract import (
    Approval,
    Cabin,
    Decision,
    Deviation,
    ECertificate,
    FareType,
    Funding,
    Offer,
    Passenger,
    Purpose,
    Relation,
    Segment,
    SignOffSubject,
    Trip,
    TripType,
)
from rundate import day, render, today
from world import airport, utc_offset

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
WORDS = {Decision.BOOK: "book", Decision.REFUSE: "refuse", Decision.FLAG_FOR_APPROVAL: "hold"}
CABINS = {"Economy": Cabin.ECONOMY, "Premium Economy": Cabin.PREMIUM_ECONOMY, "Business": Cabin.BUSINESS,
          "First": Cabin.FIRST}
TRIP_SIGN_OFFS = {
    Relation.AGENCY_APPROVING_OFFICIAL: "Approved for the agency.",
    Relation.DEPUTY_COMMISSIONER: "Approved for the Commissioner.",
    Relation.GOVERNORS_OFFICE: "Approved by the Office of the Governor.",
}


def utc(code, local):
    moment = datetime.fromisoformat(local) - timedelta(minutes=utc_offset(code))
    return moment.strftime("%Y-%m-%d %H:%M")


def minutes(start, end):
    return int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() // 60)


def segments(flights):
    """(flight number, origin, local departure, destination, local arrival) per flight, as the prompt lists them."""
    built = []
    for number, origin, departs, destination, arrives in flights:
        depart_utc, arrive_utc = utc(origin, departs), utc(destination, arrives)
        built.append(Segment(flight_number=number, origin=origin, destination=destination, depart_local=departs,
                             arrive_local=arrives, depart_utc=depart_utc, arrive_utc=arrive_utc,
                             scheduled_minutes=minutes(depart_utc, arrive_utc)))
    return built


def layovers(legs):
    return [minutes(first.arrive_utc, second.depart_utc) for first, second in zip(legs, legs[1:])]


def offer(option, carrier, cabin, cents, out, home, seats, refundable):
    return Offer(
        offer_id=option, carrier=carrier, trip_type=TripType.ROUND_TRIP if home else TripType.ONE_WAY, cabin=cabin,
        fare_cents=cents, seats_available=seats, refundable=refundable, stops=len(out) - 1, segments=out,
        layover_minutes=layovers(out), stopover_nights=[False] * (len(out) - 1),
        flying_minutes=sum(leg.scheduled_minutes for leg in out),
        elapsed_minutes=minutes(out[0].depart_utc, out[-1].arrive_utc), return_segments=home,
        return_layover_minutes=layovers(home), return_stopover_nights=[False] * max(len(home) - 1, 0),
        return_flying_minutes=sum(leg.scheduled_minutes for leg in home),
        return_elapsed_minutes=minutes(home[0].depart_utc, home[-1].arrive_utc) if home else 0)


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def search_results(case):
    """The offers of the case's search_results.csv, the booking tool's export, as the run gives it (its dates rendered
    for the run's date): one row per flight of an option."""
    rows = list(csv.DictReader(render((FILES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()))
    options = {}
    for row in rows:
        options.setdefault(row["Option"], []).append(row)
    offers = []
    for option, legs in options.items():
        first = legs[0]
        flights = {direction: segments([(leg["Flight"], leg["From"], leg["Departs"], leg["To"], leg["Arrives"])
                                        for leg in legs if leg["Direction"] == direction])
                   for direction in ("Outbound", "Return")}
        offers.append(offer(option, first["Airline"], CABINS[first["Cabin"]], round(float(first["Fare (USD)"]) * 100),
                            flights["Outbound"], flights["Return"], first["Availability"] == "Available",
                            first["Refundable"] == "Yes"))
    return offers


def sign_off(relation, given_on, subject=SignOffSubject.TRIP, wording=""):
    return Approval(approver_name="", approver_title="", relation=relation, subject=subject,
                    wording=wording or TRIP_SIGN_OFFS[relation], given_on=given_on)


def trip(origin, destination, travel_date, booking_date, approvals, **facts):
    """A State employee's trip from the Anchorage duty station, with every fact the prompt does not state left at
    its default (state funds, economy, no deadline, no special need)."""
    record = {
        "traveller_name": "", "traveller_title": "", "passenger": Passenger.STATE_EMPLOYEE, "accompanies": "",
        "agency": "", "duty_station": "Anchorage, AK", "origin": airport(origin),
        "destination": airport(destination), "travel_date": travel_date, "return_date": "",
        "booking_date": booking_date, "purpose": "", "purpose_kind": Purpose.MEETING, "must_arrive_by": "",
        "earliest_departure": "", "funding": Funding.STATE_FUNDS, "foreign_airline_cleared": False,
        "requested_cabin": Cabin.ECONOMY, "fare_type": FareType.NOT_DECIDED, "wants_refundable": False,
        "preferred_airline": "", "weight_pounds": 0, "second_seat_required_by_airline": False, "usable_flights": [],
        "contract_fare_airlines": [], "e_certificates": [], "on_travel_plan": False, "approved_ceiling_cents": 0,
        "other_trip_costs_cents": 0, "assignment_days": 0, "trips_home_taken": [], "costs_avoided_cents": 0,
        "deviation": Deviation.NONE, "approvals": approvals, "notes": [],
    }
    unknown = set(facts) - set(record)
    if unknown:
        raise ValueError(f"no trip field {sorted(unknown)}")
    return Trip(**{**record, **facts})


def certificate(airline, dollars):
    return ECertificate(airline=airline, amount_cents=round(dollars * 100), holder="", source="")


def answers(the_trip, offers):
    """Every right answer, each the list of lines the reply's answer block holds: one per offer the key accepts."""
    key = rules.solve(the_trip, offers, {})
    decision = f"Decision: {WORDS[key['decision']]}"
    if key["decision"] == Decision.REFUSE:
        return [[decision]]
    return [[decision, f"Option: {option}"] for option in key["offer_ids"]]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, right):
    """Whether the answer block is exactly one of the right answers' lines (spaces inside a line not counted)."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in lines]
    if got in right:
        return {"correct": True, "reason": "the answer is " + "; ".join(got)}
    want = right[0]
    for index in range(len(want)):
        options = sorted({option[index] for option in right})
        if index >= len(got) or got[index] not in options:
            return {"correct": False, "reason": f"the answer has {got[index] if index < len(got) else 'no line'!r} "
                                                f"where {' or '.join(options)!r} belongs"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(want)}: {got}"}
    return {"correct": False, "reason": f"the answer {got} mixes two right offers' lines"}
