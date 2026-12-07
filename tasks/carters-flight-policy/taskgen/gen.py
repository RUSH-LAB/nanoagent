"""Writes carters-flight-policy's five search_results.csv files, the booking tool's export of each search.

    python3 gen.py <repo root>

Each option is (airline, cabin, fare, available, refundable, [flights]); a flight is (number, from, departs local,
to, minutes). Arrival local times follow from the airports' standard-time UTC offsets (December, no DST).
The dates are written for a booking on 2026-12-06 and stored as placeholders counted from it ({{+16d}}): every case's
dates move with the run, the booking day being the run's date.
"""

import csv
import datetime
import hashlib
import io
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/carters-flight-policy/use-cases/files"
OFFSET = {"ATL": -300, "LGA": -300, "EWR": -300, "JFK": -300, "ORD": -360, "DFW": -360, "LAS": -480, "SEA": -480,
          "LHR": 0, "DEN": -420, "PHX": -420, "MSP": -360, "SLC": -420, "CLT": -300}
AIRLINE = {"DL": "Delta Air Lines", "AA": "American Airlines", "UA": "United Airlines", "B6": "JetBlue",
           "NK": "Spirit Airlines", "F9": "Frontier Airlines", "WN": "Southwest Airlines", "AS": "Alaska Airlines",
           "BA": "British Airways", "VS": "Virgin Atlantic"}


def option_id(case, slot):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    number = int.from_bytes(hashlib.sha256(f"carters:{case}:{slot}".encode()).digest()[:8], "big")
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


BOOKED = datetime.date(2026, 12, 6)
D = "2026-12-22"
CASES = {
    # Atlanta to New York: LaGuardia asked for, Newark (16 road miles) more than $200 cheaper.
    "001": [
        ("DL", "Economy", 412.00, True, False, [F("DL 2606", "ATL", f"{D} 07:00", "LGA", 135)]),
        ("AA", "Economy", 428.00, True, False, [F("AA 273", "ATL", f"{D} 10:05", "LGA", 130)]),
        ("DL", "Economy", 689.00, True, True, [F("DL 2606", "ATL", f"{D} 07:00", "LGA", 135)]),
        ("DL", "Business", 1140.00, True, False, [F("DL 2606", "ATL", f"{D} 07:00", "LGA", 135)]),
        ("UA", "Economy", 159.00, False, False, [F("UA 1987", "ATL", f"{D} 06:15", "EWR", 130)]),
        ("UA", "Economy", 179.00, True, False, [F("UA 2264", "ATL", f"{D} 08:40", "EWR", 130)]),
        ("NK", "Economy", 188.00, True, False, [F("NK 312", "ATL", f"{D} 13:25", "EWR", 125)]),
        ("DL", "Economy", 402.00, True, False, [F("DL 1340", "ATL", f"{D} 11:30", "EWR", 130)]),
    ],
    # The CFO to Chicago; the CEO and the President are already on DL 1180.
    "002": [
        ("DL", "Economy", 268.00, True, False, [F("DL 1180", "ATL", "2026-12-18 07:15", "ORD", 125)]),
        ("AA", "Economy", 291.00, True, False, [F("AA 2231", "ATL", "2026-12-18 08:05", "ORD", 125)]),
        ("UA", "Economy", 305.00, True, False, [F("UA 640", "ATL", "2026-12-18 09:30", "ORD", 130)]),
        ("DL", "Economy", 334.00, True, False, [F("DL 2245", "ATL", "2026-12-18 12:40", "ORD", 125)]),
        ("DL", "Business", 719.00, True, False, [F("DL 1180", "ATL", "2026-12-18 07:15", "ORD", 125)]),
        ("NK", "Economy", 249.00, False, False, [F("NK 845", "ATL", "2026-12-18 06:00", "ORD", 125)]),
    ],
    # Business to London: every nonstop is scheduled at exactly 8 hours.
    "003": [
        ("DL", "Economy", 890.00, True, False, [F("DL 30", "ATL", "2026-12-20 17:40", "LHR", 480)]),
        ("DL", "Business", 3420.00, True, False, [F("DL 30", "ATL", "2026-12-20 17:40", "LHR", 480)]),
        ("VS", "Economy", 905.00, True, False, [F("VS 104", "ATL", "2026-12-20 19:10", "LHR", 480)]),
        ("VS", "Business", 3280.00, True, False, [F("VS 104", "ATL", "2026-12-20 19:10", "LHR", 480)]),
        ("BA", "Business", 3050.00, False, False, [F("BA 226", "ATL", "2026-12-20 21:45", "LHR", 480)]),
        ("BA", "Economy", 948.00, True, False, [F("BA 226", "ATL", "2026-12-20 21:45", "LHR", 480)]),
    ],
    # An industry conference in Las Vegas, without the SVP of Human Resources' approval.
    "004": [
        ("DL", "Economy", 318.00, True, False, [F("DL 1559", "ATL", "2026-12-16 09:20", "LAS", 285)]),
        ("NK", "Economy", 199.00, False, False, [F("NK 1021", "ATL", "2026-12-16 06:30", "LAS", 280)]),
        ("F9", "Economy", 241.00, True, False, [F("F9 2290", "ATL", "2026-12-16 07:05", "DEN", 195),
                                                F("F9 1415", "DEN", "2026-12-16 09:10", "LAS", 110)]),
        ("WN", "Economy", 229.00, True, True, [F("WN 3302", "ATL", "2026-12-16 10:45", "LAS", 290)]),
        ("AA", "Economy", 297.00, True, False, [F("AA 1688", "ATL", "2026-12-16 08:00", "DFW", 145),
                                                F("AA 2471", "DFW", "2026-12-16 10:15", "LAS", 185)]),
    ],
    # Seattle with a nonstop wish: the connection is the lowest fare but saves less than $200.
    "005": [
        ("DL", "Economy", 462.00, True, False, [F("DL 1745", "ATL", "2026-12-21 08:30", "SEA", 350)]),
        ("AS", "Economy", 471.00, True, False, [F("AS 763", "ATL", "2026-12-21 10:10", "SEA", 345)]),
        ("AA", "Economy", 289.00, True, False, [F("AA 1102", "ATL", "2026-12-21 06:40", "DFW", 145),
                                                F("AA 2810", "DFW", "2026-12-21 09:05", "SEA", 265)]),
        ("UA", "Economy", 336.00, True, False, [F("UA 1520", "ATL", "2026-12-21 07:00", "DEN", 200),
                                                F("UA 931", "DEN", "2026-12-21 09:45", "SEA", 170)]),
        ("DL", "Economy", 248.00, False, False, [F("DL 2210", "ATL", "2026-12-21 06:00", "MSP", 160),
                                                 F("DL 1470", "MSP", "2026-12-21 08:20", "SEA", 225)]),
        ("DL", "Economy", 798.00, True, True, [F("DL 1745", "ATL", "2026-12-21 08:30", "SEA", 350)]),
    ],
}

HEADER = ["Option", "Airline", "Cabin", "Fare (USD)", "Availability", "Refundable", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Duration"]
for case, options in CASES.items():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    ordered = sorted(enumerate(options), key=lambda item: (item[1][5][0][2], item[1][2]))
    for slot, (code, cabin, fare, available, refundable, flights) in ordered:
        for number, origin, departs, destination, minutes in flights:
            writer.writerow([option_id(case, slot), AIRLINE[code], cabin, f"{fare:.2f}",
                             "Available" if available else "Sold out", "Yes" if refundable else "No", "Outbound",
                             number, origin, departs, destination, arrive(origin, departs, destination, minutes),
                             f"{minutes // 60}h {minutes % 60}m"])
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    relative = re.sub(r"\d{4}-\d\d-\d\d", lambda m: "{{%+dd}}" % (datetime.date.fromisoformat(m.group()) - BOOKED).days, out.getvalue())
    (ROOT / case / "search_results.csv").write_text(relative, encoding="utf-8")
