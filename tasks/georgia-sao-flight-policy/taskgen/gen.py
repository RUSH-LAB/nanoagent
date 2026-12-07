"""Writes georgia-sao-flight-policy's five search_results.csv files, the booking tool's export of each search.

    python3 gen.py <repo root>

Each option is (airline, cabin, fare, available, refundable, [flights]); a flight is (number, from, departs local,
to, minutes). Arrival local times follow from the airports' standard-time UTC offsets (December, no DST).
The dates are written for a booking on 2026-12-06 and stored as placeholders counted from it ({{+16d}}):
every case's dates move with the run, the booking day being the run's date.
"""

import csv
import re
import datetime
import hashlib
import io
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/georgia-sao-flight-policy/use-cases/files"
BOOKED = datetime.date(2026, 12, 6)
OFFSET = {"ATL": -300, "PHL": -300, "HNL": -600, "LAX": -480, "SFO": -480, "LHR": 0, "EWR": -300, "JFK": -300,
          "ORD": -360, "DEN": -420}
AIRLINE = {"DL": "Delta Air Lines", "AA": "American Airlines", "UA": "United Airlines", "BA": "British Airways",
           "VS": "Virgin Atlantic", "WN": "Southwest Airlines"}


def option_id(case, slot):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    number = int.from_bytes(hashlib.sha256(f"georgia-sao:{case}:{slot}".encode()).digest()[:8], "big")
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
    # A hearing date that may move: every refundable fare is more than $150 over the same flights' nonrefundable fare.
    "001": [
        ("DL", "Economy", 289.00, True, False, [F("DL 1420", "ATL", "2026-12-21 07:15", "PHL", 130)]),
        ("DL", "Economy", 449.00, True, True, [F("DL 1420", "ATL", "2026-12-21 07:15", "PHL", 130)]),
        ("AA", "Economy", 305.00, True, False, [F("AA 1893", "ATL", "2026-12-21 09:40", "PHL", 125)]),
        ("AA", "Economy", 468.00, True, True, [F("AA 1893", "ATL", "2026-12-21 09:40", "PHL", 125)]),
        ("DL", "Economy", 262.00, False, False, [F("DL 2284", "ATL", "2026-12-21 06:00", "PHL", 130)]),
        ("DL", "Business", 690.00, True, False, [F("DL 1420", "ATL", "2026-12-21 07:15", "PHL", 130)]),
    ],
    # Business to Honolulu, with only the supervisor's trip approval on file.
    "002": [
        ("DL", "Economy", 784.00, True, False, [F("DL 655", "ATL", "2026-12-28 09:30", "HNL", 645)]),
        ("DL", "Business", 2450.00, True, False, [F("DL 655", "ATL", "2026-12-28 09:30", "HNL", 645)]),
        ("UA", "Economy", 712.00, True, False, [F("UA 2105", "ATL", "2026-12-28 07:00", "LAX", 290),
                                                F("UA 1176", "LAX", "2026-12-28 10:30", "HNL", 345)]),
        ("UA", "Business", 2295.00, True, False, [F("UA 2105", "ATL", "2026-12-28 07:00", "LAX", 290),
                                                  F("UA 1176", "LAX", "2026-12-28 10:30", "HNL", 345)]),
        ("AA", "Business", 2180.00, False, False, [F("AA 2410", "ATL", "2026-12-28 08:15", "LAX", 290),
                                                   F("AA 163", "LAX", "2026-12-28 12:05", "HNL", 340)]),
    ],
    # A federally funded trip to London: the cheapest fares are British airlines'.
    "003": [
        ("VS", "Economy", 812.00, True, False, [F("VS 104", "ATL", "2026-12-27 19:10", "LHR", 480)]),
        ("BA", "Economy", 845.00, True, False, [F("BA 226", "ATL", "2026-12-27 21:45", "LHR", 480)]),
        ("DL", "Economy", 868.00, True, False, [F("DL 30", "ATL", "2026-12-27 17:40", "LHR", 480)]),
        ("UA", "Economy", 851.00, True, False, [F("UA 1652", "ATL", "2026-12-27 14:05", "EWR", 130),
                                                F("UA 940", "EWR", "2026-12-27 18:00", "LHR", 415)]),
        ("AA", "Economy", 829.00, False, False, [F("AA 3108", "ATL", "2026-12-27 13:20", "JFK", 135),
                                                 F("AA 100", "JFK", "2026-12-27 18:30", "LHR", 420)]),
        ("DL", "Business", 3920.00, True, False, [F("DL 30", "ATL", "2026-12-27 17:40", "LHR", 480)]),
    ],
    # Chicago, with a $180 Delta credit from a cancelled trip.
    "004": [
        ("UA", "Economy", 259.00, True, False, [F("UA 1288", "ATL", "2026-12-22 08:10", "ORD", 125)]),
        ("AA", "Economy", 274.00, True, False, [F("AA 1550", "ATL", "2026-12-22 10:25", "ORD", 130)]),
        ("DL", "Economy", 329.00, True, False, [F("DL 1180", "ATL", "2026-12-22 07:15", "ORD", 125)]),
        ("DL", "Economy", 488.00, True, True, [F("DL 1180", "ATL", "2026-12-22 07:15", "ORD", 125)]),
        ("WN", "Economy", 239.00, False, False, [F("WN 2207", "ATL", "2026-12-22 06:30", "ORD", 125)]),
    ],
    # A nonstop wanted to Denver; the United connection saves $210 and adds exactly two hours.
    "005": [
        ("DL", "Economy", 489.00, True, False, [F("DL 1975", "ATL", "2026-12-29 08:00", "DEN", 205)]),
        ("UA", "Economy", 279.00, True, False, [F("UA 1301", "ATL", "2026-12-29 07:30", "ORD", 125),
                                                F("UA 744", "ORD", "2026-12-29 09:15", "DEN", 160)]),
        ("DL", "Economy", 512.00, True, False, [F("DL 2210", "ATL", "2026-12-29 12:35", "DEN", 205)]),
        ("WN", "Economy", 455.00, False, False, [F("WN 1120", "ATL", "2026-12-29 09:05", "DEN", 210)]),
        ("DL", "Business", 1190.00, True, False, [F("DL 1975", "ATL", "2026-12-29 08:00", "DEN", 205)]),
    ],
}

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
                                         "Outbound", number, origin, departs, destination,
                                         arrive(origin, departs, destination, minutes),
                                         f"{minutes // 60}h {minutes % 60:02d}m"]))
    for _, row in sorted(rows, key=lambda item: item[0]):
        writer.writerow(row)
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    relative = re.sub(r"\d{4}-\d\d-\d\d", lambda m: "{{%+dd}}" % (datetime.date.fromisoformat(m.group()) - BOOKED).days, out.getvalue())
    (ROOT / case / "search_results.csv").write_text(relative, encoding="utf-8")
