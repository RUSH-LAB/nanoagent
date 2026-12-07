"""Writes each case's flight_search.csv and hotels.csv from the student's fixtures (the scenario's candidate
itineraries and its destination city's hotels), as a booking tool exports them. Run from the repo root."""

import csv
import sys
from pathlib import Path

REPO = Path.cwd()
SUB = REPO / "submissions/gates-vendor-flight-ranking"
TASK = REPO / "tasks/gates-vendor-flight-ranking"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.fixtures import scenario, world  # noqa: E402
from plugin.rules import candidates, destination_city, itinerary_segments  # noqa: E402

CASES = {"001": "boston-board-retreat", "002": "los-angeles-media-screening", "003": "mexico-city-nutrition-summit",
         "004": "tampa-grantee-expo", "005": "toronto-immunization-forum"}
FLIGHT_HEADER = ["Option", "Airline", "Flight", "From", "Departs", "To", "Arrives", "Flight time", "Economy (USD)",
                 "Premium economy (USD)", "Business (USD)"]
HOTEL_HEADER = ["Property ID", "Property", "Brand", "City", "Nightly rate before tax (USD)", "Taxes per night (USD)"]


def money(cents):
    return "" if cents is None else f"{cents / 100:.2f}"


w = world()
for case, scenario_id in CASES.items():
    s = scenario(scenario_id)
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "flight_search.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(FLIGHT_HEADER)
        for itinerary in candidates(w, s):
            fares = itinerary["fares_cents"]
            assert fares["first"] is None
            for segment in itinerary_segments(w, itinerary):
                minutes = segment["in_air_minutes"]
                writer.writerow([itinerary["itinerary_id"], w["carriers"][segment["marketing_carrier"]]["name"],
                                 segment["flight"], segment["origin"], segment["depart_local"].replace("T", " "),
                                 segment["destination"], segment["arrive_local"].replace("T", " "),
                                 f"{minutes // 60}h {minutes % 60:02d}m", money(fares["economy"]),
                                 money(fares["premium_economy"]), money(fares["business"])])
    city = destination_city(w, s)
    with open(folder / "hotels.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HOTEL_HEADER)
        for hotel in sorted(w["hotels"].values(), key=lambda h: h["name"]):
            if hotel["city"] == city:
                writer.writerow([hotel["hotel_id"], hotel["name"], hotel["brand"], city,
                                 money(hotel["rate_before_tax_cents"]), money(hotel["tax_cents"])])
    print(case, scenario_id, s["origin"], s["destination"], s["preferred_departure_local"],
          w["travelers"][s["traveler_id"]]["name"], "|", s["request_text"])
