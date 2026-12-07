"""Writes each case's search_results.csv from the student's flight world (its scenarios and world.py), as a
booking tool exports a search: one row per flight, the option's fare on each of its rows, round trips with a
Direction column. Every case's dates move with the run: they are written as placeholders counted from the booking day
(BOOKED, the run's date). Run from the repo root: python3 tasks/ontario-travel-flight-policy/taskgen/gen.py"""

import csv
import io
import json
import sys
from datetime import date
from pathlib import Path

REPO = Path.cwd()
TASK = REPO / "tasks/ontario-travel-flight-policy"
DATA = REPO / "submissions/ontario-travel-flight-policy/src/plugin/data"
sys.path[:0] = [str(TASK / "verifiers"), str(Path(__file__).resolve().parents[3] / "benchmark/taskgen")]

import world  # noqa: E402
from relate import relative  # noqa: E402

BOOKED = date(2026, 12, 6)  # the scenarios' booking day

CASES = {"001": "garnet-moor", "002": "kelp-arbor", "003": "vetch-harbor", "004": "iris-kettle",
         "005": "moss-quill"}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", "Fare (CAD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]


def duration(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


def rows(offer):
    if any(offer.stopover_nights) or any(offer.return_stopover_nights):
        raise ValueError("a ticketed stopover has no place in the export")
    for direction, segments in (("Outbound", offer.segments), ("Return", offer.return_segments)):
        for segment in segments:
            yield [offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
                   "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
                   direction, segment.flight_number, segment.origin, segment.depart_local, segment.destination,
                   segment.arrive_local, duration(segment.scheduled_minutes)]


background = json.loads((DATA / "handbook.json").read_text())["background_offers"]
for case, scenario_id in CASES.items():
    scenario = json.loads((DATA / f"scenarios/{scenario_id}.json").read_text())
    scenario["world"]["handbook_background"] = background
    offers, _ = world.trip_offers(scenario)
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    handle = io.StringIO(newline="")
    writer = csv.writer(handle)
    writer.writerow(HEADER)
    for offer in offers:
        writer.writerows(rows(offer))
    (folder / "search_results.csv").write_text(relative(handle.getvalue(), BOOKED), encoding="utf-8", newline="")
    print(case, scenario_id, len(offers), "offers")
