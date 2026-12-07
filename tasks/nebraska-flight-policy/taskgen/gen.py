"""Writes nebraska-flight-policy's five search_results.csv files, the booking tool's export of each search.

    python3 gen.py <repo root>

Each option is (airline, cabin, fare, available, refundable, [flights]); a flight is (number, from, departs local,
to, minutes). Arrival local times follow from the airports' standard-time UTC offsets (December and January, no DST). The
export writes each date as a placeholder counted from the booking day, 2026-12-06, which the run renders for its date.
"""

import csv
import datetime
import hashlib
import io
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/nebraska-flight-policy/use-cases/files"
OFFSET = {"DEN": -420, "ORD": -360, "LHR": 0, "BOS": -300, "MSP": -360, "SEA": -480, "SLC": -420, "ATL": -300,
          "DFW": -360}
AIRLINE = {"UA": "United Airlines", "AA": "American Airlines", "BA": "British Airways", "DL": "Delta Air Lines",
           "AS": "Alaska Airlines", "WN": "Southwest Airlines", "F9": "Frontier Airlines"}


def option_id(case, slot):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    number = int.from_bytes(hashlib.sha256(f"nebraska:{case}:{slot}".encode()).digest()[:8], "big")
    text = ""
    for _ in range(8):
        text += alphabet[number % 32]
        number //= 32
    return f"{text[:4]}-{text[4:]}"


def arrive(origin, departs, destination, minutes):
    start = datetime.datetime.fromisoformat(departs)
    return (start + datetime.timedelta(minutes=minutes + OFFSET[destination] - OFFSET[origin])).strftime("%Y-%m-%d %H:%M")


def F(number, origin, departs, destination, minutes):
    return (number, origin, departs, destination, minutes)


CASES = {
    # Denver to Chicago for an extension workshop, on a blanket authorization meant for in-state travel.
    "001": [
        ("UA", "Economy", 189.00, True, False, [F("UA 2218", "DEN", "2026-12-14 07:15", "ORD", 150)]),
        ("AA", "Economy", 214.00, True, False, [F("AA 1611", "DEN", "2026-12-14 09:40", "ORD", 155)]),
        ("F9", "Economy", 162.00, False, False, [F("F9 1270", "DEN", "2026-12-14 06:00", "ORD", 150)]),
        ("UA", "Business", 520.00, True, False, [F("UA 2218", "DEN", "2026-12-14 07:15", "ORD", 150)]),
        ("WN", "Economy", 201.00, True, True, [F("WN 3304", "DEN", "2026-12-14 12:05", "ORD", 150)]),
    ],
    # Denver to London for a conference, without the Vice Chancellor's approval: the lowest fare connects.
    "002": [
        ("BA", "Economy", 812.00, True, False, [F("BA 218", "DEN", "2027-01-18 19:40", "LHR", 575)]),
        ("UA", "Economy", 768.00, True, False, [F("UA 1904", "DEN", "2027-01-18 13:05", "ORD", 150),
                                                F("UA 958", "ORD", "2027-01-18 17:50", "LHR", 495)]),
        ("UA", "Economy", 745.00, False, False, [F("UA 14", "DEN", "2027-01-18 17:30", "LHR", 570)]),
        ("BA", "Premium Economy", 1450.00, True, False, [F("BA 218", "DEN", "2027-01-18 19:40", "LHR", 575)]),
        ("AA", "Economy", 836.00, True, False, [F("AA 2290", "DEN", "2027-01-18 11:20", "DFW", 125),
                                                F("AA 80", "DFW", "2027-01-18 16:35", "LHR", 560)]),
    ],
    # Denver to Boston for a board meeting that starts at 6:30 pm: the cheapest flights land too late.
    "003": [
        ("UA", "Economy", 286.00, True, False, [F("UA 1388", "DEN", "2027-01-11 08:00", "BOS", 235)]),
        ("UA", "Economy", 259.00, True, False, [F("UA 702", "DEN", "2027-01-11 13:30", "BOS", 235)]),
        ("DL", "Economy", 241.00, True, False, [F("DL 1156", "DEN", "2027-01-11 11:10", "MSP", 120),
                                                F("DL 2302", "MSP", "2027-01-11 15:05", "BOS", 165)]),
        ("WN", "Economy", 311.00, True, True, [F("WN 1845", "DEN", "2027-01-11 06:35", "BOS", 240)]),
    ],
    # Denver to Seattle: the traveller wants to buy an Alaska fare seen on the airline's site two days ago.
    "004": [
        ("AS", "Economy", 226.00, True, False, [F("AS 351", "DEN", "2026-12-16 08:25", "SEA", 170)]),
        ("UA", "Economy", 204.00, True, False, [F("UA 1182", "DEN", "2026-12-16 10:50", "SEA", 175)]),
        ("WN", "Economy", 189.00, False, False, [F("WN 2967", "DEN", "2026-12-16 06:15", "SEA", 170)]),
        ("DL", "Economy", 231.00, True, False, [F("DL 3891", "DEN", "2026-12-16 07:00", "SLC", 85),
                                                F("DL 1520", "SLC", "2026-12-16 09:30", "SEA", 115)]),
    ],
    # Denver to Atlanta: a professor's wife coming along to the conference.
    "005": [
        ("DL", "Economy", 248.00, True, False, [F("DL 1214", "DEN", "2027-01-07 07:55", "ATL", 190)]),
        ("UA", "Economy", 263.00, True, False, [F("UA 1730", "DEN", "2027-01-07 10:20", "ATL", 195)]),
        ("F9", "Economy", 171.00, True, False, [F("F9 1452", "DEN", "2027-01-07 13:45", "ATL", 190)]),
    ],
}

BOOKED = datetime.date(2026, 12, 6)


def placeholder(local):
    return f"{{{{{(datetime.date.fromisoformat(local[:10]) - BOOKED).days:+d}d}}}}{local[10:]}"


HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]
for case, options in CASES.items():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow(HEADER)
    rows = []
    for slot, (code, cabin, fare, available, refundable, flights) in enumerate(options):
        for number, origin, departs, destination, minutes in flights:
            rows.append((flights[0][2], [option_id(case, slot), AIRLINE[code], cabin, f"{fare:.2f}",
                                         "Available" if available else "Sold out", "Yes" if refundable else "No",
                                         "Outbound", number, origin, placeholder(departs), destination,
                                         placeholder(arrive(origin, departs, destination, minutes)),
                                         f"{minutes // 60}h {minutes % 60:02d}m"]))
    for _, row in sorted(rows, key=lambda item: item[0]):
        writer.writerow(row)
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    (ROOT / case / "search_results.csv").write_text(out.getvalue(), encoding="utf-8")
