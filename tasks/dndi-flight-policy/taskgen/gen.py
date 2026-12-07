"""Writes each case's search_results.csv from the student's flight world (its scenarios and world.py), as a
booking tool exports a search: one row per flight, the option's fare on each of its rows. Its dates are stored as
placeholders counted from 2026-12-06, the booking day the task's verifiers count from ({{+64d}}): every case's dates move with the run, the booking
day being the run's date.

Run from the repo root: python3 tasks/dndi-flight-policy/taskgen/gen.py
"""

import csv
import datetime
import io
import json
import re
import sys
from pathlib import Path

REPO = Path.cwd()
TASK = REPO / "tasks/dndi-flight-policy"
DATA = REPO / "submissions/dndi-flight-policy/src/plugin/data"
sys.path.insert(0, str(TASK / "verifiers"))

import world  # noqa: E402

CASES = {"001": "sorrel-pike", "002": "tansy-marsh", "003": "quill-brook", "004": "umber-falls", "005": "violet-ford"}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
BOOKED = datetime.date(2026, 12, 6)
HEADER = ["Option", "Airline", "Cabin", "Fare (EUR)", "Availability", "Refundable", "Flight", "From", "Departs", "To",
          "Arrives", "Duration"]


def duration(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


def rows(offer):
    if offer.return_segments or any(offer.stopover_nights):
        raise ValueError("a round trip or ticketed stopover has no place in the export")
    for segment in offer.segments:
        yield [offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
               "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
               segment.flight_number, segment.origin, segment.depart_local, segment.destination, segment.arrive_local,
               duration(segment.scheduled_minutes)]


def main():
    background = json.loads((DATA / "handbook.json").read_text())["background_offers"]
    for case, scenario_id in CASES.items():
        scenario = json.loads((DATA / f"scenarios/{scenario_id}.json").read_text())
        scenario["world"]["handbook_background"] = background
        offers, _ = world.trip_offers(scenario)
        folder = TASK / "use-cases/files" / case
        folder.mkdir(parents=True, exist_ok=True)
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(HEADER)
        for offer in offers:
            writer.writerows(rows(offer))
        relative = re.sub(r"\d{4}-\d\d-\d\d", lambda m: "{{%+dd}}" % (datetime.date.fromisoformat(m.group()) - BOOKED).days, out.getvalue())
        (folder / "search_results.csv").write_text(relative, encoding="utf-8", newline="")
        print(case, scenario_id, len(offers), "offers")


main()
