"""The case input as the student's solver (rules.solve) takes it: the fare search export read into Offers, the
request's facts into a Trip, and the solver's answer written as the skill's answer line. Every case's dates move with
the run: the request is written on the run's date (rundate.today) and its other dates are counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import Airport, Cabin, FamilyStatus, Offer, Refusal, Segment, TicketType, Trip
from rules import assignment_days, days_between, solve
from rundate import day, render, today

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
TICKET = {"Round trip": TicketType.ROUND_TRIP, "Two one-ways": TicketType.TWO_ONE_WAYS}


def segment(row):
    hours, rest = row["Flight time"].split("h ")
    return Segment(row["From"], row["To"], row["Flight"], "", "", row["Departs"], int(hours) * 60 + int(rest.rstrip("m")))


def read_offers(case):
    """Every option of the case's fare_search.csv as the run gives it (its dates rendered for the run's date), one row
    per flight, an option's rows together."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "fare_search.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [Offer(rows[0]["Option"], rows[0]["Airline"], TICKET[rows[0]["Ticket"]], Cabin(rows[0]["Cabin"].upper()),
                  rows[0]["Refundable"] == "Yes", round(float(rows[0]["Total fare (USD)"]) * 100),
                  [segment(row) for row in rows if row["Direction"] == "Outbound"],
                  [segment(row) for row in rows if row["Direction"] == "Return"]) for rows in groups.values()]


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the day the request is written)."""
    return day(steps, today).isoformat()


def visit(name, tda, home, start, end, family, keeps_home, last_visit, approved, miles, outbound, back, today):
    """A Trip from what the request says; the frequency rule counts from the assignment's start when there was no
    home visit yet."""
    return Trip(
        traveller_name=name, tda=Airport(tda, "", ""), home=Airport(home, "", ""), assignment_start=start,
        assignment_end=end, assignment_days=assignment_days(start, end), family_status=FamilyStatus(family),
        duplicate_housing_obligation=keeps_home, manager_approved=approved, last_home_visit=last_visit,
        days_since_previous_visit=days_between(last_visit or start, outbound), outbound_date=outbound,
        return_date=back, booking_date=today, days_before_departure=days_between(today, outbound),
        estimated_driving_miles=miles)


def expected(case, trip):
    """The answer line and every answer the rules accept (the cheapest qualifying offers tie)."""
    answer = solve(trip, read_offers(case))
    if answer.refusal is not Refusal.NONE:
        return [f"Refused: {answer.refusal.value}"]
    return [f"Booked: {offer_id}" for offer_id in answer.correct]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, accepted):
    """The answer is one line, one of the accepted ones."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if len(lines) != 1 or lines[0] not in accepted:
        return {"correct": False, "reason": f"the answer is {lines}, expected one of {accepted}"}
    return {"correct": True, "reason": f"the answer is {lines[0]}"}
