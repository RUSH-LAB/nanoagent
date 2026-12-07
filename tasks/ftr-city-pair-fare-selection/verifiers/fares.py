"""The five cases' shared solver (copied into tasks/ftr-city-pair-fare-selection/verifiers/fares.py): a case's travel
authorization (trip.json) and GSA City Pair awards file (city_pairs.csv), turned into the student's world and scenario
and priced by the student's rules.oracle, and the check of the final reply's answer."""

import csv
import json
import re
from pathlib import Path

from rules import oracle
from world import day_number, route_key, stamp_minutes

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
CABIN = {"economy": "economy", "premium_economy": "premium economy", "business": "business"}
DECISION = {"use_contract_fare": "contract fare", "use_non_contract_fare": "non-contract fare"}


def dollars(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def load(case):
    """The student's world and scenario for the case."""
    trip = json.loads((FILES / case / "trip.json").read_text(encoding="utf-8"))
    with open(FILES / case / "city_pairs.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    pairs = {}
    for row in rows:
        pairs.setdefault(route_key(row["ORIGIN_AIRPORT_ABBREV"], row["DESTINATION_AIRPORT_ABBREV"]), []).append(row)
    rate = trip["per_diem"]["mie_rate_cents"]
    start, end = trip["per_diem"]["travel_status_start_local"], trip["per_diem"]["travel_status_end_local"]
    world = {"airports": {trip[end_]["code"]: trip[end_] for end_ in ("origin", "destination")},
             "per_diem": {"trip": {"meals_usd": None if rate is None else rate // 100}}, "city_pairs": pairs}
    scenario = {
        "scenario": case, "traveler": trip["traveler"], "origin": trip["origin"]["code"],
        "destination": trip["destination"]["code"], "travel_date": trip["travel_date"],
        "requested_cabin": trip["requested_cabin"], "scheduled_journey_minutes": trip["scheduled_journey_minutes"],
        "ca_seats_available": trip["ca_seats_available"], "public_fare_offer": trip["public_fare_offer"],
        "per_diem": {"location_id": "trip", "travel_status_minutes": stamp_minutes(end) - stamp_minutes(start),
                     "calendar_days": day_number(end[:10]) - day_number(start[:10]) + 1},
    }
    return world, scenario


def solve(case):
    """The answer's lines."""
    key = oracle(*load(case))
    if key["decision"] == "not_eligible":
        return ["Decision: not eligible"]
    return [
        f"Decision: {DECISION[key['decision']]}",
        f"Carrier: {key['carrier']}",
        f"Fare type: {key['fare_type'].replace('non_contract', 'non-contract')}",
        f"Fare: {dollars(key['fare_cents'])}",
        f"Cabin ceiling: {CABIN[key['max_authorizable_cabin']]}",
        f"M&IE: {'none' if key['mie_total_cents'] is None else dollars(key['mie_total_cents'])}",
    ]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        wrong = next((f"{got!r} should be {want!r}" for got, want in zip(lines, expected) if got != want),
                     f"{len(lines)} lines, not {len(expected)}")
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}: {wrong}"}
    return {"correct": True, "reason": f"the answer is {lines!r}"}
