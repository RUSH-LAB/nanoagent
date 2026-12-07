"""Lists the student's scenarios with their answer keys: .venv/bin/python survey.py <repo>"""

import sys
from pathlib import Path

SUB = Path(sys.argv[1]) / "submissions/opml-flight-policy"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

for p in sorted((SUB / "src/plugin/data/scenarios").glob("*.json")):
    trip, offers, slots, key = answer_key(scenario(p.stem))
    print(p.stem, trip.passenger.value, trip.travel_kind.value, trip.funder, trip.requested_cabin.value,
          trip.contract_cabin.value, trip.origin.code, trip.destination.code, trip.request_submitted, trip.travel_date,
          "nonstop" if trip.wants_nonstop else "", trip.fare_budget_cents or "", trip.rail_fare_cents or "",
          [(s.role.value, s.subject.value) for s in trip.sign_offs], "->", key["decision"].value, key["offer_ids"],
          len(offers), "offers")
    print("   ", sorted(key))
