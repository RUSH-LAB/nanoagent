"""Writes each case's search_results.csv from the student's flight world (its scenarios and world.py), as a booking
tool exports a search: one row per flight, the option's fare on each of its rows.

Run from the repo root: python3 tasks/idi-flight-policy/taskgen/gen.py
"""

import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

REPO = Path.cwd()
TASK = REPO / "tasks/idi-flight-policy"
DATA = REPO / "submissions/idi-flight-policy/src/plugin/data"
sys.path.insert(0, str(TASK / "verifiers"))

import world  # noqa: E402

CASES = {"001": "heather-cove", "002": "umber-loch", "003": "larch-mere", "004": "maple-tarn", "005": "violet-crag"}
# Each case's booking day in its scenario: the run's date, which every date in its export is counted from.
BOOKED = {"001": "2027-03-15", "002": "2027-03-08", "003": "2027-02-01", "004": "2026-12-17", "005": "2027-05-18"}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", "Fare (NOK)", "Availability", "Refundable", "Flight", "From", "Departs", "To",
          "Arrives", "Duration"]


def duration(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


def relative(text, booked):
    """A cell with its YYYY-MM-DD date written as a placeholder counted from the booking day."""
    return re.sub(r"\b\d{4}-\d{2}-\d{2}\b", lambda found: "{{%+dd}}" % (date.fromisoformat(found.group())
                  - date.fromisoformat(booked)).days, text)


def rows(offer, booked):
    if offer.return_segments or any(offer.stopover_nights):
        raise ValueError("a round trip or ticketed stopover has no place in the export")
    for segment in offer.segments:
        yield [offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
               "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
               segment.flight_number, segment.origin, relative(segment.depart_local, booked), segment.destination,
               relative(segment.arrive_local, booked),
               duration(segment.scheduled_minutes)]


def main():
    background = json.loads((DATA / "handbook.json").read_text())["background_offers"]
    for case, scenario_id in CASES.items():
        scenario = json.loads((DATA / f"scenarios/{scenario_id}.json").read_text())
        scenario["world"]["handbook_background"] = background
        offers, _ = world.trip_offers(scenario)
        folder = TASK / "use-cases/files" / case
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "search_results.csv", "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(HEADER)
            for offer in offers:
                writer.writerows(rows(offer, BOOKED[case]))
        print(case, scenario_id, len(offers), "offers")


main()
