"""Writes each tamucc-flight-policy case's search export (search_results.csv) from the student's scenarios, as Concur
exports a search: one row per flight, the option's fare on each of its rows, and the State Travel Management
Program contract airline's fares marked. Run from the submission root with uv:
uv run python tasks/tamucc-flight-policy/taskgen/gen.py <task folder>
Its dates are stored as placeholders counted from the trip's booking date ({{+22d}}): every case's dates move with the
run, the booking day being the run's date."""

import csv
import datetime
import io
import re
import sys
from pathlib import Path

sys.path[:0] = [".", "src"]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

CASES = {"001": "heron-flats", "002": "willow-strand", "003": "juniper-reef", "004": "verbena-isle",
         "005": "pecan-shoal"}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Fare type", "Availability", "Contract", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]

task = Path(sys.argv[1])
for case, name in CASES.items():
    trip, offers, _, key = answer_key(scenario(name))
    if any(offer.return_segments for offer in offers):
        raise ValueError(f"{name}: the export holds one-way fares only")
    folder = task / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    handle = io.StringIO()
    writer = csv.writer(handle)
    writer.writerow(HEADER)
    for offer in offers:
        for segment in offer.segments:
            writer.writerow([
                offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
                "Refundable" if offer.refundable else "Non-refundable",
                "Available" if offer.seats_available else "Sold out",
                "STMP contract" if offer.carrier == trip.state_contract_airline else "",
                segment.flight_number, segment.origin, segment.depart_local, segment.destination,
                segment.arrive_local, f"{segment.scheduled_minutes // 60}h {segment.scheduled_minutes % 60:02d}m"])
    booked = datetime.date.fromisoformat(trip.booking_date)
    relative = re.sub(r"\d{4}-\d\d-\d\d", lambda m: "{{%+dd}}" % (datetime.date.fromisoformat(m.group()) - booked).days, handle.getvalue())
    (folder / "search_results.csv").write_text(relative, encoding="utf-8", newline="")
    print(case, name, key["decision"].value, key["offer_ids"])
