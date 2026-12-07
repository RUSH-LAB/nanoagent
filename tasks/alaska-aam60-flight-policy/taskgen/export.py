"""Writes each case's search_results.csv, the booking tool's export, from the offers the verifiers held in words.
Run once from tasks/alaska-aam60-flight-policy/verifiers, before the verifiers switch to reading the CSV."""

import csv
import importlib
import random
import sys
from pathlib import Path

sys.path.insert(0, ".")

FILES = Path("../use-cases/files")
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CABINS = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}


def option_id(rng):
    return "".join(rng.choice(ALPHABET) for _ in range(4)) + "-" + "".join(rng.choice(ALPHABET) for _ in range(4))


for case in ("001", "002", "003", "004", "005"):
    verifier = importlib.import_module(f"verifier_{case}")
    rng = random.Random(f"alaska-{case}")
    rows = []
    offers = sorted(verifier.OFFERS, key=lambda offer: offer.segments[0].depart_local)
    for offer in offers:
        option = option_id(rng)
        for direction, legs in (("Outbound", offer.segments), ("Return", offer.return_segments)):
            for leg in legs:
                rows.append([option, offer.carrier, CABINS[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
                             "Available" if offer.seats_available else "Sold out",
                             "Yes" if offer.refundable else "No", direction, leg.flight_number, leg.origin,
                             leg.depart_local, leg.destination, leg.arrive_local,
                             f"{leg.scheduled_minutes // 60}h {leg.scheduled_minutes % 60:02d}m"])
    folder = FILES / case
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "search_results.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight",
                      "From", "Departs", "To", "Arrives", "Duration"])
        out.writerows(rows)
    print(case, len(rows))
