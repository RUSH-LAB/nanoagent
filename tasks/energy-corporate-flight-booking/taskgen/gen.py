"""Writes each case's fare_search.csv from the student's flight world (world.offers_for), as a travel booking tool
exports a round-trip search: one row per flight, an option's ticket, cabin, refundability and total fare on each.
Its dates are written as placeholders counted from the day the case's request is written (WRITTEN), since every case's
dates move with the run; to_relative.json (run with benchmark/taskgen/relate.py) does the same for the prompts.

Run from the repo root: python3 tasks/energy-corporate-flight-booking/taskgen/gen.py
"""

import csv
import io
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "benchmark/taskgen"))
from relate import relative  # noqa: E402

REPO = Path.cwd()
SUB = REPO / "submissions/energy-corporate-flight-booking"
TASK = REPO / "tasks/energy-corporate-flight-booking"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin import world  # noqa: E402
from plugin.rules import minute_number  # noqa: E402

# case: (assignment airport, home airport, outbound date, return date)
CASES = {"001": ("IAH", "DEN", "2027-01-12", "2027-01-15"), "002": ("SEA", "ORD", "2027-01-19", "2027-01-22"),
         "003": ("ATL", "MSP", "2027-01-22", "2027-01-25"), "004": ("PHX", "BOS", "2027-02-05", "2027-02-08"),
         "005": ("LAS", "MCO", "2027-01-19", "2027-01-21")}
# The day each case's request is written: the run's date, from which its dates are counted.
WRITTEN = {"001": "2026-12-29", "002": "2027-01-06", "003": "2027-01-04", "004": "2027-01-15", "005": "2026-12-06"}
TICKET = {"ROUND_TRIP": "Round trip", "TWO_ONE_WAYS": "Two one-ways"}
# The student's world prices every refundable fare above its non-refundable twin, so case 001's search also lists a
# United refundable round trip (IAH is a United hub) cheaper than the compliant Southwest fare: the rule against
# refundable fares then decides the case.
EXTRA = {"001": [
    ["20270112-20270115-06", "United Airlines", "Round trip", "Economy", "Yes", "319.40", "Outbound", "UA 1544", "IAH",
     "2027-01-12 07:10", "DEN", "2027-01-12 08:12", "2h 02m"],
    ["20270112-20270115-06", "United Airlines", "Round trip", "Economy", "Yes", "319.40", "Return", "UA 1871", "DEN",
     "2027-01-15 16:40", "IAH", "2027-01-15 19:42", "2h 02m"],
]}
HEADER = ["Option", "Airline", "Ticket", "Cabin", "Refundable", "Total fare (USD)", "Direction", "Flight", "From",
          "Departs", "To", "Arrives", "Flight time"]


def rows(offer):
    for direction, segments in (("Outbound", offer.outbound), ("Return", offer.inbound)):
        for s in segments:
            arrive = world.local_text(minute_number(s.arrive), s.destination)
            yield [offer.offer_id, offer.carrier, TICKET[offer.ticket.value], offer.cabin.value.title(),
                   "Yes" if offer.refundable else "No", f"{offer.fare_cents / 100:.2f}", direction, s.flight_number,
                   s.origin, s.depart_local, s.destination, arrive, f"{s.air_minutes // 60}h {s.air_minutes % 60:02d}m"]


for case, (tda, home, out, back) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    offers = world.offers_for(tda, home, out, back)
    handle = io.StringIO(newline="")
    writer = csv.writer(handle)
    writer.writerow(HEADER)
    for offer in offers:
        writer.writerows(rows(offer))
    writer.writerows(EXTRA.get(case, []))
    (folder / "fare_search.csv").write_text(relative(handle.getvalue(), date.fromisoformat(WRITTEN[case])),
                                            encoding="utf-8", newline="")
    print(case, tda, home, len(offers), "offers")
