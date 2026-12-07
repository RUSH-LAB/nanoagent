"""The case input as the student's oracle (rules.py) takes it: the flight search and hotel exports read into its
world tables, the request's facts into a scenario, and the oracle's booking written as the skill's answer lines."""

import csv
import json
import re
from pathlib import Path

from rules import allowed_cabin, compliant_hotels, ranking

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
# Where the case airports are: their city, and whether they are in the fifty states or D.C. (the student's
# airports.json).
AIRPORTS = {"SEA": ("Seattle", True), "BOS": ("Boston", True), "JFK": ("New York City", True),
            "LAX": ("Los Angeles", True), "MEX": ("Mexico City", False), "TPA": ("Tampa", True),
            "HNL": ("Honolulu", True), "YYZ": ("Toronto", False), "SFO": ("San Francisco", True),
            "ORD": ("Chicago", True), "DEN": ("Denver", True), "MSP": ("Minneapolis", True), "LAS": ("Las Vegas", True),
            "PHX": ("Phoenix", True), "DFW": ("Dallas", True), "ATL": ("Atlanta", True), "IAH": ("Houston", True)}
CABIN = {"economy": "Economy", "premium_economy": "Premium economy", "business": "Business"}


def cents(text):
    return round(float(text) * 100) if text else None


def stamp(text):
    return text.replace(" ", "T")


def read_world(case):
    """The student's world tables for one case: its airports, the search's segments and itineraries, the hotels."""
    segments, itineraries = {}, {}
    with open(CASES / case / "flight_search.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            segment_id = f"{row['Option']}-{len(segments)}"
            hours, rest = row["Flight time"].split("h ")
            segments[segment_id] = {
                "segment_id": segment_id, "flight": row["Flight"], "marketing_carrier": row["Flight"].split()[0],
                "origin": row["From"], "destination": row["To"], "depart_local": stamp(row["Departs"]),
                "arrive_local": stamp(row["Arrives"]), "in_air_minutes": int(hours) * 60 + int(rest.rstrip("m"))}
            itinerary = itineraries.setdefault(row["Option"], {
                "itinerary_id": row["Option"], "segment_ids": [],
                "fares_cents": {"economy": cents(row["Economy (USD)"]),
                                "premium_economy": cents(row["Premium economy (USD)"]),
                                "business": cents(row["Business (USD)"]), "first": None}})
            itinerary["segment_ids"].append(segment_id)
    with open(CASES / case / "hotels.csv", newline="", encoding="utf-8") as handle:
        hotels = {row["Property ID"]: {"hotel_id": row["Property ID"], "name": row["Property"], "brand": row["Brand"],
                                       "city": row["City"], "rate_before_tax_cents": cents(row["Nightly rate before tax (USD)"]),
                                       "tax_cents": cents(row["Taxes per night (USD)"])} for row in csv.DictReader(handle)}
    airports = {code: {"code": code, "city": city, "us_50_states_dc": home} for code, (city, home) in AIRPORTS.items()}
    return {"airports": airports, "segments": segments, "itineraries": itineraries, "hotels": hotels}


def expected(case, origin, destination, date, preferred_departure):
    """The answer lines: the flight option to book, the highest cabin allowed on it, and the hotel."""
    world = read_world(case)
    trip = {"scenario": case, "origin": origin, "destination": destination, "departure_date": date,
            "preferred_departure_local": preferred_departure}
    selected = ranking(world, trip)[0]
    hotel = compliant_hotels(world, trip)[0]
    return [f"Flight: {selected}", f"Cabin: {CABIN[allowed_cabin(world, trip, world['itineraries'][selected])]}",
            f"Hotel: {hotel['name']}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        line = got[index] if index < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "the flight, cabin and hotel match"}
