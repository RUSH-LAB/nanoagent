"""The case input as the student's solver (rules.solve) takes it: the booking tool's export, search_results.csv (one row
per flight, an option's rows together), read into offers, and what the message says (RECORD) built into a Trip; the
solver's key written as the skill's answer lines. Every case's dates move with the run: the booking day is the run's
date (rundate.today) and the others are counted from it."""

import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path

from contract import Airport, Cabin, DateMode, Operator, TravellerType, Trip
from rules import solve
from rundate import day, render, today

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


@dataclass
class Leg:
    """A flight of an option, with what rules.solve reads of a segment."""
    bag_fee_cents: int


@dataclass
class Choice:
    """An option of the export, with what rules.solve reads of an offer."""
    offer_id: str
    operator: Operator
    cabin: Cabin
    fare_cents: int
    total_air_minutes: int
    depart_date: str
    segments: list

    @property
    def scheduled(self):
        return self.operator is Operator.COMMERCIAL


def cents(text):
    dollars, _, part = text.partition(".")
    return int(dollars) * 100 + int(part.ljust(2, "0"))


def minutes(text):
    hours, rest = text.split("h ")
    return int(hours) * 60 + int(rest.rstrip("m"))


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def read_offers(case):
    """Every option of the case's search_results.csv as the run gives it (its dates rendered for the run's date)."""
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [Choice(option, Operator.CHARTER if rows[0]["Service"] == "Charter" else Operator.COMMERCIAL,
                   Cabin(rows[0]["Cabin"].upper()), cents(rows[0]["Fare (USD)"]), sum(minutes(r["Air time"]) for r in rows),
                   rows[0]["Departs"][:10], [Leg(cents(r["Bag fee (USD)"])) for r in rows])
            for option, rows in groups.items()]


def place(facts):
    return Airport(facts["code"], "", "", facts["country"], facts["continent"])


def key(case, record):
    """(refusal, every right option, what the traveller pays for the bag in cents)."""
    trip = Trip(record["traveller_name"], TravellerType(record["traveller_type"]), place(record["origin"]),
                place(record["destination"]), record["booking_date"], DateMode(record["date_mode"]), record["date_from"],
                record["date_to"], record["wants_business"], record["wants_checked_bag"])
    answer = solve(trip, read_offers(case))
    return answer.refusal.value, answer.correct, answer.out_of_pocket_cents


def lines(offer_id, pays):
    return ["Decision: BOOK", f"Offer: {offer_id}", f"Traveller pays: ${pays // 100}.{pays % 100:02d}"]


def expected(case, record):
    refusal, correct, pays = key(case, record)
    return ["Decision: REFUSE"] if refusal != "NONE" else lines(correct[0], pays)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, case, record):
    refusal, correct, pays = key(case, record)
    allowed = [["Decision: REFUSE"]] if refusal != "NONE" else [lines(offer_id, pays) for offer_id in correct]
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if got not in allowed:
        return {"correct": False, "reason": f"{got} is not a right answer; the right ones are {allowed}"}
    return {"correct": True, "reason": "matches"}
