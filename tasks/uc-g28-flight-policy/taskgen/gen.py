"""Writes each uc-g28-flight-policy case's search export (search_results.csv) from the student's scenarios, as a
booking tool exports a search: one row per flight, the option's fare on each of its rows, local times at each
airport. Run from the submission root with uv:
uv run python tasks/uc-g28-flight-policy/taskgen/gen.py <task folder>"""

import csv
import sys
from pathlib import Path

sys.path[:0] = [".", "src"]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

CASES = {"001": "amber-quay", "002": "pewter-moth", "003": "sorrel-dune", "004": "ochre-bracken",
         "005": "nimbus-reed"}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Fare type", "Availability", "Flight", "From", "Departs", "To",
          "Arrives", "Duration"]

task = Path(sys.argv[1])
for case, name in CASES.items():
    trip, offers, _, key = answer_key(scenario(name))
    if any(offer.return_segments for offer in offers):
        raise ValueError(f"{name}: the export holds one-way fares only")
    folder = task / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "search_results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        for offer in offers:
            for segment in offer.segments:
                writer.writerow([
                    offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
                    "Refundable" if offer.refundable else "Non-refundable",
                    "Available" if offer.seats_available else "Sold out",
                    segment.flight_number, segment.origin, segment.depart_local, segment.destination,
                    segment.arrive_local, f"{segment.scheduled_minutes // 60}h {segment.scheduled_minutes % 60:02d}m"])
    print(case, name, key["decision"].value, key["offer_ids"])
