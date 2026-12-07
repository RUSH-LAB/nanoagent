"""Writes ipa-flight-policy's five search_results.csv files, the booking tool's export of each search.

    python3 gen.py <repo root>

Each option is (airline, cabin, fare, available, refundable, [flights]); a flight is (number, from, departs local,
to, minutes). Arrival local times follow from the airports' standard-time UTC offsets (January, no DST). The
export writes each date as a placeholder counted from the booking day, 2026-12-06, which the run renders for its date.
"""

import csv
import datetime
import hashlib
import io
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/ipa-flight-policy/use-cases/files"
OFFSET = {"NBO": 180, "JNB": 120, "DCA": -300, "ORD": -360, "EWR": -300, "JFK": -300, "LHR": 0, "BOS": -300,
          "SFO": -480, "ATL": -300, "CLT": -300}
AIRLINE = {"KQ": "Kenya Airways", "SA": "South African Airways", "AA": "American Airlines", "UA": "United Airlines",
           "DL": "Delta Air Lines", "BA": "British Airways", "VS": "Virgin Atlantic", "B6": "JetBlue"}


def option_id(case, slot):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    number = int.from_bytes(hashlib.sha256(f"ipa:{case}:{slot}".encode()).digest()[:8], "big")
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
    # A Kenya office manager to Johannesburg with only the Assignment Supervisor's sign-off.
    "001": [
        ("KQ", "Economy", 410.00, True, False, [F("KQ 762", "NBO", "2027-01-11 07:10", "JNB", 250)]),
        ("SA", "Economy", 445.00, True, False, [F("SA 183", "NBO", "2027-01-11 13:00", "JNB", 255)]),
        ("KQ", "Economy", 640.00, True, True, [F("KQ 762", "NBO", "2027-01-11 07:10", "JNB", 250)]),
        ("KQ", "Business", 1240.00, True, False, [F("KQ 762", "NBO", "2027-01-11 07:10", "JNB", 250)]),
        ("SA", "Economy", 389.00, False, False, [F("SA 187", "NBO", "2027-01-11 18:40", "JNB", 255)]),
    ],
    # Washington to Chicago: the lowest fare connects through Newark, the nonstop costs more.
    "002": [
        ("AA", "Economy", 289.00, True, False, [F("AA 2140", "DCA", "2026-12-14 08:00", "ORD", 140)]),
        ("UA", "Economy", 214.00, True, False, [F("UA 3512", "DCA", "2026-12-14 06:30", "EWR", 75),
                                                F("UA 1147", "EWR", "2026-12-14 08:40", "ORD", 150)]),
        ("UA", "Economy", 312.00, True, False, [F("UA 618", "DCA", "2026-12-14 10:15", "ORD", 145)]),
        ("AA", "Economy", 199.00, False, False, [F("AA 1302", "DCA", "2026-12-14 06:00", "ORD", 140)]),
    ],
    # A federally funded trip from New York to London: British airlines are cheaper.
    "003": [
        ("BA", "Economy", 612.00, True, False, [F("BA 112", "JFK", "2026-12-17 18:30", "LHR", 405)]),
        ("VS", "Economy", 634.00, True, False, [F("VS 4", "JFK", "2026-12-17 19:45", "LHR", 410)]),
        ("AA", "Economy", 701.00, True, False, [F("AA 100", "JFK", "2026-12-17 18:15", "LHR", 415)]),
        ("DL", "Economy", 728.00, True, False, [F("DL 1", "JFK", "2026-12-17 21:30", "LHR", 420)]),
        ("UA", "Economy", 689.00, False, False, [F("UA 14", "EWR", "2026-12-17 20:00", "LHR", 410)]),
    ],
    # Premium economy to San Francisco on a doctor's note, without the CFO's approval.
    "004": [
        ("UA", "Economy", 342.00, True, False, [F("UA 1520", "BOS", "2027-01-06 08:05", "SFO", 395)]),
        ("UA", "Premium Economy", 718.00, True, False, [F("UA 1520", "BOS", "2027-01-06 08:05", "SFO", 395)]),
        ("B6", "Economy", 365.00, True, False, [F("B6 433", "BOS", "2027-01-06 10:30", "SFO", 400)]),
        ("B6", "Premium Economy", 689.00, False, False, [F("B6 433", "BOS", "2027-01-06 10:30", "SFO", 400)]),
        ("DL", "Premium Economy", 795.00, True, False, [F("DL 2414", "BOS", "2027-01-06 07:00", "ATL", 175),
                                                         F("DL 1260", "ATL", "2027-01-06 10:15", "SFO", 315)]),
    ],
    # A refundable ticket wanted to Atlanta.
    "005": [
        ("DL", "Economy", 198.00, True, False, [F("DL 2287", "JFK", "2026-12-15 07:45", "ATL", 150)]),
        ("DL", "Economy", 451.00, True, True, [F("DL 2287", "JFK", "2026-12-15 07:45", "ATL", 150)]),
        ("B6", "Economy", 214.00, True, False, [F("B6 517", "JFK", "2026-12-15 09:20", "ATL", 155)]),
        ("AA", "Economy", 229.00, True, False, [F("AA 4410", "JFK", "2026-12-15 06:10", "CLT", 120),
                                                F("AA 1985", "CLT", "2026-12-15 08:45", "ATL", 75)]),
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
