"""Writes each case's search_results.csv from the student's flight world (its scenarios and world.py), as the
state's booking tool exports a search: one row per flight, the option's fare on each of its rows, and the fare type
marking the state's contracted fares.

Run from the repo root: python3 tasks/caltrans-flight-policy/taskgen/gen.py
"""

import csv
import json
import sys
from pathlib import Path

REPO = Path.cwd()
TASK = REPO / "tasks/caltrans-flight-policy"
DATA = REPO / "submissions/caltrans-flight-policy/src/plugin/data"
sys.path.insert(0, str(TASK / "verifiers"))

import world  # noqa: E402

CASES = {"001": "agate-cove", "002": "egret-shoal", "003": "dune-sparrow", "004": "hazel-kiln", "005": "coyote-dell"}
# Changes to the student's scenarios, so that every rule a plausible mistake skips decides some case. Case 001: the
# cheap out-of-state fare is Delta's (any airline is allowed out of state, only Southwest in state), and a cheaper
# Southwest flight is sold out.
CARRIER = {"001": {"wn": "DL"}}
EXTRA = {"001": ({"wn-early": {"carrier": "WN", "depart": "06:10"}},
                 [{"slot": "wn-early-saver", "flight": "wn-early", "cabin": "ECONOMY", "fare_cents": 14900,
                   "seats": False}])}
CABIN = {"ECONOMY": "Economy", "PREMIUM_ECONOMY": "Premium Economy", "BUSINESS": "Business", "FIRST": "First"}
KIND = {"CAPACITY_CONTROLLED": "State contract (capacity-controlled)", "YCAL": "State contract (YCAL)"}
# The booking day every case's dates count from: the export writes them as placeholders that the run renders.
BOOKED = "2026-11-23"
HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Fare type", "Availability", "Flight", "From", "Departs", "To",
          "Arrives", "Duration"]


def duration(minutes):
    return f"{minutes // 60}h {minutes % 60:02d}m"


def placeholder(local):
    """A local YYYY-MM-DD HH:MM with its date as a placeholder counted from the booking day."""
    return f"{{{{+{world.days_between(BOOKED, local[:10])}d}}}}{local[10:]}"


def fare_type(trip, offer):
    if not offer.refundable:
        return "Non-refundable"
    for fare in trip["contract_fares"]:
        if fare["carrier"] == offer.carrier and fare["fare_cents"] == offer.fare_cents:
            return KIND[fare["kind"]]
    raise ValueError(f"{offer.offer_id}: a refundable fare that is not a contract fare")


def main():
    background = json.loads((DATA / "handbook.json").read_text())["background_offers"]
    for case, scenario_id in CASES.items():
        scenario = json.loads((DATA / f"scenarios/{scenario_id}.json").read_text())
        scenario["world"]["handbook_background"] = background
        for name, carrier in CARRIER.get(case, {}).items():
            scenario["world"]["searches"][0]["flights"][name]["carrier"] = carrier
        if case in EXTRA:
            flights, extra = EXTRA[case]
            scenario["world"]["searches"][0]["flights"].update(flights)
            scenario["world"]["searches"][0]["offers"].extend(extra)
        offers, _ = world.trip_offers(scenario)
        if any(offer.return_segments or any(offer.stopover_nights) for offer in offers):
            raise ValueError(f"{scenario_id}: the export holds one-way fares without stopovers only")
        folder = TASK / "use-cases/files" / case
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "search_results.csv", "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(HEADER)
            for offer in offers:
                for segment in offer.segments:
                    writer.writerow([
                        offer.offer_id, offer.carrier, CABIN[offer.cabin.value], f"{offer.fare_cents / 100:.2f}",
                        fare_type(scenario["trip"], offer), "Available" if offer.seats_available else "Sold out",
                        segment.flight_number, segment.origin, placeholder(segment.depart_local), segment.destination,
                        placeholder(segment.arrive_local), duration(segment.scheduled_minutes)])
        print(case, scenario_id, len(offers), "offers")


main()
