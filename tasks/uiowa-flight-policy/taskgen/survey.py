"""Lists the student's scenarios with their answer keys: .venv/bin/python survey.py <repo>"""

import sys
from pathlib import Path

SUB = Path(sys.argv[1]) / "submissions/uiowa-flight-policy"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

for p in sorted((SUB / "src/plugin/data/scenarios").glob("*.json")):
    trip, offers, slots, key = answer_key(scenario(p.stem))
    print(p.stem, trip.requested_cabin.value, trip.origin.code, trip.destination.code, trip.business_destination.code,
          trip.travel_date, trip.must_arrive_by or "-", "airline=" + trip.requested_airline if trip.requested_airline else "",
          "upgrade" if trip.upgrade_plan else "", "medical" if trip.medical_documentation else "",
          "agreement" if trip.travel_agreement else "", "personal" if trip.personal_plans else "",
          [(s.name, s.role.value, s.subject.value, s.given) for s in trip.sign_offs], "->", key["decision"].value,
          key["offer_ids"], len(offers), "offers", sorted({o.trip_type.value for o in offers}))
