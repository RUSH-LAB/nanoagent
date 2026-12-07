"""Writes fsd-africa-flight-policy's five search_results.csv files, the booking tool's export of each search.

    python3 gen.py <repo root>

Each option is (airline, cabin, fare, available, refundable, [flights]); a flight is (number, from, departs local,
to, minutes). Arrival local times follow from the airports' standard-time UTC offsets (January, no DST).
"""

import csv
import datetime
import hashlib
import io
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/fsd-africa-flight-policy/use-cases/files"
OFFSET = {"NBO": 180, "JNB": 120, "CAI": 120, "LHR": 0, "AMS": 60, "DXB": 240, "DOH": 180, "IST": 180}
AIRLINE = {"KQ": "Kenya Airways", "BA": "British Airways", "EK": "Emirates", "QR": "Qatar Airways", "MS": "EgyptAir",
           "SA": "South African Airways", "KL": "KLM", "TK": "Turkish Airlines"}


def option_id(case, slot):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    number = int.from_bytes(hashlib.sha256(f"fsd-africa:{case}:{slot}".encode()).digest()[:8], "big")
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
    # A JG5 programme manager asks for business to London; every nonstop is over 7 hours, and Emirates via Dubai is
    # the cheapest economy fare.
    "001": [
        ("KQ", "Economy", 812.00, True, False, [F("KQ 100", "NBO", "2027-01-18 23:40", "LHR", 525)]),
        ("KQ", "Business", 3640.00, True, False, [F("KQ 100", "NBO", "2027-01-18 23:40", "LHR", 525)]),
        ("BA", "Economy", 845.00, True, False, [F("BA 64", "NBO", "2027-01-18 21:15", "LHR", 530)]),
        ("BA", "Business", 3890.00, True, False, [F("BA 64", "NBO", "2027-01-18 21:15", "LHR", 530)]),
        ("EK", "Economy", 598.00, True, False, [F("EK 720", "NBO", "2027-01-18 16:40", "DXB", 315),
                                                F("EK 3", "DXB", "2027-01-19 02:40", "LHR", 480)]),
        ("KQ", "Economy", 1290.00, True, True, [F("KQ 100", "NBO", "2027-01-18 23:40", "LHR", 525)]),
    ],
    # A non-executive director to a board meeting in Johannesburg, asking for business.
    "002": [
        ("KQ", "Economy", 430.00, True, False, [F("KQ 762", "NBO", "2027-01-26 07:10", "JNB", 255)]),
        ("KQ", "Business", 1240.00, True, False, [F("KQ 762", "NBO", "2027-01-26 07:10", "JNB", 255)]),
        ("SA", "Economy", 455.00, True, False, [F("SA 183", "NBO", "2027-01-26 13:00", "JNB", 250)]),
        ("SA", "Business", 1180.00, True, False, [F("SA 183", "NBO", "2027-01-26 13:00", "JNB", 250)]),
        ("KQ", "Business", 1095.00, False, False, [F("KQ 766", "NBO", "2027-01-26 18:45", "JNB", 255)]),
        ("KQ", "Economy", 398.00, False, False, [F("KQ 766", "NBO", "2027-01-26 18:45", "JNB", 255)]),
    ],
    # The CFO (JG9, ExCo) to London in business; three ExCo members are already on KQ 100.
    "003": [
        ("KQ", "Business", 3950.00, True, False, [F("KQ 100", "NBO", "2027-02-08 23:40", "LHR", 525)]),
        ("BA", "Business", 4280.00, True, False, [F("BA 64", "NBO", "2027-02-08 21:15", "LHR", 530)]),
        ("KQ", "Economy", 860.00, True, False, [F("KQ 100", "NBO", "2027-02-08 23:40", "LHR", 525)]),
        ("BA", "Economy", 905.00, True, False, [F("BA 64", "NBO", "2027-02-08 21:15", "LHR", 530)]),
        ("EK", "Economy", 640.00, True, False, [F("EK 720", "NBO", "2027-02-08 16:40", "DXB", 315),
                                                F("EK 3", "DXB", "2027-02-09 02:40", "LHR", 480)]),
        ("KQ", "Business", 5400.00, True, True, [F("KQ 100", "NBO", "2027-02-08 23:40", "LHR", 525)]),
    ],
    # A flexible fare to Cairo for a workshop whose dates may move: the DCS has approved it, the CFO not yet.
    "004": [
        ("KQ", "Economy", 420.00, True, False, [F("KQ 310", "NBO", "2027-01-20 08:00", "CAI", 300)]),
        ("KQ", "Economy", 690.00, True, True, [F("KQ 310", "NBO", "2027-01-20 08:00", "CAI", 300)]),
        ("MS", "Economy", 455.00, True, False, [F("MS 850", "NBO", "2027-01-20 03:15", "CAI", 305)]),
        ("MS", "Economy", 655.00, True, True, [F("MS 850", "NBO", "2027-01-20 03:15", "CAI", 305)]),
        ("EK", "Economy", 590.00, True, True, [F("EK 722", "NBO", "2027-01-20 10:00", "DXB", 315),
                                               F("EK 927", "DXB", "2027-01-20 19:30", "CAI", 255)]),
        ("EK", "Economy", 365.00, True, False, [F("EK 722", "NBO", "2027-01-20 10:00", "DXB", 315),
                                                F("EK 927", "DXB", "2027-01-20 19:30", "CAI", 255)]),
    ],
    # A JG7 analyst asks for business to a training course in Amsterdam; the cheapest nonstop is sold out.
    "005": [
        ("KQ", "Economy", 690.00, False, False, [F("KQ 116", "NBO", "2027-02-14 23:55", "AMS", 515)]),
        ("KQ", "Business", 3310.00, True, False, [F("KQ 116", "NBO", "2027-02-14 23:55", "AMS", 515)]),
        ("KL", "Economy", 760.00, True, False, [F("KL 566", "NBO", "2027-02-14 23:30", "AMS", 520)]),
        ("KL", "Business", 3475.00, True, False, [F("KL 566", "NBO", "2027-02-14 23:30", "AMS", 520)]),
        ("TK", "Economy", 540.00, True, False, [F("TK 608", "NBO", "2027-02-14 05:20", "IST", 405),
                                                F("TK 1951", "IST", "2027-02-14 13:05", "AMS", 230)]),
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
    (ROOT / case / "search_results.csv").write_text(out.getvalue(), encoding="utf-8")
