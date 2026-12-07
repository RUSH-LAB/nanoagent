"""Writes each case's search_results.csv from the student's flight world (its scenarios and world.py), as a
corporate booking tool exports a search: one row per flight, the option's fare on each of its rows.

Run from the repo root: python3 tasks/anixter-flight-policy/taskgen/gen.py
"""

import csv
import json
import sys
from pathlib import Path

REPO = Path.cwd()
TASK = REPO / "tasks/anixter-flight-policy"
DATA = REPO / "submissions/anixter-flight-policy/src/plugin/data"
sys.path.insert(0, str(TASK / "verifiers"))

import world  # noqa: E402

CASES = {"001": "aspen-knoll", "002": "ember-shoal", "003": "fennel-cliff", "004": "mossy-weir", "005": "heron-scree"}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
# Case 005's search also lists a cheaper nonstop that is sold out, so the rule that a sold-out fare cannot be
# bought decides the case.
EXTRA = {"005": ({"aa-early": {"carrier": "AA", "depart": "06:50"}},
                 [{"slot": "aa-early-economy", "flight": "aa-early", "cabin": "ECONOMY", "fare_cents": 23900,
                   "seats": False}])}
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]


def duration(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


def rows(offer):
    for direction, segments in (("Outbound", offer.segments), ("Return", offer.return_segments)):
        for segment in segments:
            yield [offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
                   "Available" if offer.seats_available else "Sold out", "Yes" if offer.refundable else "No",
                   direction, segment.flight_number, segment.origin, segment.depart_local, segment.destination,
                   segment.arrive_local, duration(segment.scheduled_minutes)]


def main():
    background = json.loads((DATA / "handbook.json").read_text())["background_offers"]
    for case, scenario_id in CASES.items():
        scenario = json.loads((DATA / f"scenarios/{scenario_id}.json").read_text())
        scenario["world"]["handbook_background"] = background
        if case in EXTRA:
            flights, extra = EXTRA[case]
            scenario["world"]["searches"][0]["flights"].update(flights)
            scenario["world"]["searches"][0]["offers"].extend(extra)
        offers, _ = world.trip_offers(scenario)
        if any(any(offer.stopover_nights) or any(offer.return_stopover_nights) for offer in offers):
            raise ValueError(f"{scenario_id}: a ticketed stopover has no column in the export")
        folder = TASK / "use-cases/files" / case
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "search_results.csv", "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(HEADER)
            for offer in offers:
                writer.writerows(rows(offer))
        print(case, scenario_id, len(offers), "offers")


main()
