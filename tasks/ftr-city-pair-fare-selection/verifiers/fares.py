"""The five cases' shared solver (copied into tasks/ftr-city-pair-fare-selection/verifiers/fares.py): a case's travel
authorization as the travel system prints it (travel_authorization.txt) and GSA City Pair awards file (awards_2027.csv, one copy in files/001),
turned into the student's world and scenario and priced by the student's rules.oracle, and the check of the final
reply's answer. airports.json (the student's) gives each airport's city code, country and whether it is in the
continental US."""

import csv
import json
import re
from pathlib import Path

from rules import oracle
from world import day_number, route_key, stamp_minutes

HERE = Path(__file__).resolve().parent
FILES = HERE.parent / "use-cases" / "files"
AIRPORTS = {a["code"]: a for a in json.loads((HERE / "airports.json").read_text(encoding="utf-8"))}
CABIN = {"economy": "economy", "premium_economy": "premium economy", "business": "business"}
DECISION = {"use_contract_fare": "contract fare", "use_non_contract_fare": "non-contract fare"}
TRAVELER = {"Federal civilian employee": "federal_civilian", "District of Columbia Courts employee": "dc_courts",
            "Contractor": "contractor", "District of Columbia government employee": "dc_government"}
REQUESTED = {"Economy": "economy", "Premium economy": "premium_economy", "Business": "business", "First": "first"}


def dollars(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def cents(text):
    whole, _, part = text.replace(",", "").partition(".")
    return int(whole) * 100 + int((part + "00")[:2])


def field(form, label):
    return re.search(rf"^{re.escape(label)}:\s*(.+)$", form, re.M)[1].strip()


def load(case):
    """The student's world and scenario for the case."""
    form = (FILES / case / "travel_authorization.txt").read_text(encoding="utf-8")
    with open(FILES / "001" / "awards_2027.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    pairs = {}
    for row in rows:
        pairs.setdefault(route_key(row["ORIGIN_AIRPORT_ABBREV"], row["DESTINATION_AIRPORT_ABBREV"]), []).append(row)
    flights = re.findall(r"^Flight \d+: \S+ \S+ ([A-Z]{3}) (\d{4}-\d\d-\d\d) \d\d:\d\d to ([A-Z]{3})", form, re.M)
    origin, destination, travel_date = flights[0][0], flights[-1][2], flights[0][1]
    rate = field(form, "M&IE rate")
    start = field(form, "Travel status begins").replace(" ", "T")
    end = field(form, "Travel status ends").replace(" ", "T")
    quote = field(form, "Public fare quote")
    offer = None
    if quote != "none":
        found = re.fullmatch(r".+ \((\w\w)\), \$([\d,.]+) one way, (open to the general public|government travelers "
                             r"only), adds \$([\d,.]+) of other trip costs", quote)
        offer = {"carrier": found[1], "fare_cents": cents(found[2]),
                 "restricted_to_government": found[3] != "open to the general public", "added_trip_costs_cents": cents(found[4])}
    world = {"airports": {code: AIRPORTS[code] for code in (origin, destination)},
             "per_diem": {"trip": {"meals_usd": None if rate.startswith("none") else cents(rate.split()[0].lstrip("$")) // 100}},
             "city_pairs": pairs}
    scenario = {
        "scenario": case, "traveler": {"employer_type": TRAVELER[field(form, "Traveler type")]}, "origin": origin,
        "destination": destination, "travel_date": travel_date,
        "requested_cabin": REQUESTED[field(form, "Requested cabin")],
        "scheduled_journey_minutes": int(re.search(r"\((\d+) minutes\)", field(form, "Scheduled journey time"))[1]),
        "ca_seats_available": field(form, "Capacity-controlled (_CA) seats") == "available",
        "public_fare_offer": offer,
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
