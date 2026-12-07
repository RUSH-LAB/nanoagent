"""Shows scenarios' requests, trip records and offers: .venv/bin/python show.py <repo> <scenario>..."""

import json
import sys
from pathlib import Path

SUB = Path(sys.argv[1]) / "submissions/uiowa-flight-policy"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario  # noqa: E402

for sid in sys.argv[2:]:
    data = scenario(sid)
    raw = json.loads((SUB / f"src/plugin/data/scenarios/{sid}.json").read_text())
    trip, offers, slots, key = answer_key(data)
    print("=====", sid, raw["category"], raw.get("twin_fact"), "|", raw["request"])
    print({k: v for k, v in raw["trip"].items() if v not in ("", 0, False, [])})
    for o in offers:
        print("  ", o.offer_id, o.carrier, o.cabin.value, o.fare_cents, "seats" if o.seats_available else "SOLD",
              "refund" if o.refundable else "", [s.flight_number + " " + s.origin + ">" + s.destination for s in o.segments])
    print("  ->", key["decision"].value, key["offer_ids"], key["explanation"][:400])
