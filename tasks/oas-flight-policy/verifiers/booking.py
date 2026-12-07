"""The case input as the student's solver (rules.solve) takes it: the booking tool's export, search_results.csv (one row
per flight, an option's rows together, Outbound then Return), read into Offers, and what the coordinator's message
says (RECORD, the student's trip record) built into a Trip; the solver's key is written as the skill's answer lines.
Every case's dates move with the run: the booking day is the run's date (rundate.today) and the others are
counted from it."""

import csv
import json
import re
from pathlib import Path

from contract import Cabin, Decision, Offer, Segment, Trip, TripType
from rundate import day, render, today
from rules import solve
from scenarios import build
from world import minute_text, utc_minute, utc_offset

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


def leg(rows):
    """The segments, the ground minutes between them, the flying and the elapsed minutes of one direction."""
    out = [segment(row) for row in rows]
    ground = [utc_minute(after.depart_utc) - utc_minute(before.arrive_utc) for before, after in zip(out, out[1:])]
    flying = sum(s.scheduled_minutes for s in out)
    return out, ground, flying, (flying + sum(ground)) if out else 0


def offer(rows):
    first = rows[0]
    out, ground, flying, elapsed = leg([row for row in rows if row["Direction"] == "Outbound"])
    back, back_ground, back_flying, back_elapsed = leg([row for row in rows if row["Direction"] == "Return"])
    return Offer(
        offer_id=first["Option"], carrier=first["Airline"], trip_type=TripType.ROUND_TRIP if back else TripType.ONE_WAY,
        cabin=CABIN[first["Cabin"]], fare_cents=round(float(first["Fare (USD)"]) * 100),
        seats_available=first["Availability"] == "Available", refundable=first["Refundable"] == "Yes", stops=len(out) - 1,
        segments=out, layover_minutes=ground, stopover_nights=[False] * len(ground), flying_minutes=flying,
        elapsed_minutes=elapsed, return_segments=back, return_layover_minutes=back_ground,
        return_stopover_nights=[False] * len(back_ground), return_flying_minutes=back_flying, return_elapsed_minutes=back_elapsed)


def dated(steps):
    """The YYYY-MM-DD date a placeholder's ``steps`` name on this run (``+0d``: the booking day, today)."""
    return day(steps, today).isoformat()


def read_offers(case):
    groups = {}
    for row in csv.DictReader(render((CASES / case / "search_results.csv").read_text(encoding="utf-8"), today).splitlines()):
        groups.setdefault(row["Option"], []).append(row)
    return [offer(rows) for rows in groups.values()]


def key(case, record):
    """The decision and the offers it accepts, any one of which is right."""
    answer = solve(build(Trip, record, "trip"), read_offers(case), {})
    return WORD[answer["decision"]], answer["offer_ids"]


def expected(case, record):
    """One right answer: the decision, then the first accepted offer (none for a refusal)."""
    decision, offers = key(case, record)
    return [f"Decision: {decision}", *(f"Offer: {offer_id}" for offer_id in offers[:1])]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, case, record):
    decision, offers = key(case, record)
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if not lines or lines[0] != f"Decision: {decision}":
        return {"correct": False, "reason": f"first line {lines[0] if lines else None!r}, expected 'Decision: {decision}'"}
    rest = lines[1:]
    if not offers:
        return {"correct": not rest, "reason": "a refusal" if not rest else f"a refusal names no offer, but got {rest}"}
    allowed = [f"Offer: {offer_id}" for offer_id in offers]
    if rest not in [[line] for line in allowed]:
        return {"correct": False, "reason": f"{rest} is not one offer the policy allows here ({', '.join(allowed)})"}
    return {"correct": True, "reason": "matches"}
