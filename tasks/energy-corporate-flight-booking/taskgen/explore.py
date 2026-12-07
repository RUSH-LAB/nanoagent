"""Driving miles of airport pairs and the offers of candidate visits: python3 explore.py (from the repo root)."""
import sys
from pathlib import Path

SUB = Path.cwd() / "submissions/energy-corporate-flight-booking"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin import world  # noqa: E402
from plugin.rules import fare_compliant  # noqa: E402

for a, b in [("LAX", "SFO"), ("LAX", "SAN"), ("LAS", "PHX"), ("LAS", "LAX"), ("IAH", "DEN"), ("SEA", "ORD"),
             ("LAS", "MCO"), ("DFW", "AUS"), ("BOS", "PHL"), ("ATL", "BNA"), ("CLT", "ATL"), ("DEN", "SLC"),
             ("PHX", "SAN"), ("AUS", "IAH"), ("BOS", "DCA"), ("MSP", "STL"), ("DTW", "ORD")]:
    print(a, b, world.driving_miles(a, b))
for a, b, out, back in [("IAH", "DEN", "2027-01-12", "2027-01-15"), ("SEA", "ORD", "2027-01-19", "2027-01-22"),
                        ("LAS", "MCO", "2027-01-19", "2027-01-21"), ("PHX", "BOS", "2027-02-05", "2027-02-08"),
                        ("ATL", "MSP", "2027-01-22", "2027-01-25"), ("DFW", "SEA", "2027-03-04", "2027-03-07")]:
    print("==", a, b, out, back)
    for o in world.offers_for(a, b, out, back):
        print("  ", o.offer_id, o.carrier, o.ticket.value, o.cabin.value, o.refundable, o.fare_cents,
              "OK" if fare_compliant(o) else "", [s.flight_number for s in o.outbound], [s.flight_number for s in o.inbound])
