"""Every scenario of the gates submission with its candidates, hotels and answer key: python3 explore.py (repo root)."""
import sys
from pathlib import Path

SUB = Path.cwd() / "submissions/gates-vendor-flight-ranking"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.fixtures import scenario, world  # noqa: E402
from plugin.rules import (banned_reason, candidates, destination_city, is_domestic, itinerary_segments,  # noqa: E402
                          lodging_cap, oracle)

w = world()
for path in sorted((SUB / "src/plugin/data/scenarios").glob("*.json")):
    s = scenario(path.stem)
    key = oracle(w, s)
    city = destination_city(w, s)
    print(f"== {path.stem} {s['origin']}->{s['destination']} {'dom' if is_domestic(w, s) else 'intl'} pref {s['preferred_departure_local']} -> {key['selected_itinerary_id']} {key['allowed_cabin']} {key['hotel_id']}")
    print("   ", s["request_text"][:260])
    for it in candidates(w, s):
        segs = itinerary_segments(w, it)
        print("     ", it["itinerary_id"], [(g["flight"], g["depart_local"][11:], g["in_air_minutes"]) for g in segs], it["fares_cents"])
    for h in w["hotels"].values():
        if h["city"] == city:
            print("      H", h["hotel_id"], h["name"], h["brand"], h["rate_before_tax_cents"], "cap", lodging_cap(city), banned_reason(h) or "")
