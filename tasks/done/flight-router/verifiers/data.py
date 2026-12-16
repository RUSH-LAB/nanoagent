"""The airports and the flights between them, built from OpenFlights' airports.dat and routes.dat as every case
starts with them, by the rules of the student's tests/build_data.py:

- An airport is a row of airports.dat with an IATA code of three capital letters; its city and country are kept as
  written ("\\N" becomes an empty city, which no city name finds).
- A flight is a row of routes.dat between two different airports that airports.dat has, leaving out the rows whose
  plane lands on the way (stops above 0); the airline is dropped, so a flight is a pair of airports.
"""

import csv
import re
from pathlib import Path

OPENFLIGHTS = Path(__file__).resolve().parent.parent / "use-cases/files/001"
MISSING = "\\N"


def read(name: str) -> list[list[str]]:
    return list(csv.reader((OPENFLIGHTS / name).read_text(encoding="utf-8").splitlines()))


def build() -> tuple[dict[str, tuple[str, str]], dict[str, list[str]]]:
    """Every airport, code -> (city, country), and every airport's flights, code -> the codes it flies to."""
    airports = {}
    for row in read("airports.dat"):
        code, city, country = row[4], row[2], row[3]
        if re.fullmatch(r"[A-Z]{3}", code):
            airports[code] = ("" if city == MISSING else city, country)
    flights: dict[str, set[str]] = {}
    for row in read("routes.dat"):
        origin, destination, stops = row[2], row[4], row[7]
        if stops == "0" and origin != destination and origin in airports and destination in airports:
            flights.setdefault(origin, set()).add(destination)
    return dict(sorted(airports.items())), {code: sorted(flights[code]) for code in sorted(flights)}


AIRPORTS, _flights = build()
# code -> the codes of the airports it has a flight to, space-separated and sorted
FLIGHTS = {code: " ".join(destinations) for code, destinations in _flights.items()}
