"""Searches with no compliant offer but a refundable economy round trip: python3 scan.py (repo root)."""
import sys
from pathlib import Path

SUB = Path.cwd() / "submissions/energy-corporate-flight-booking"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin import world  # noqa: E402
from plugin.rules import date_of, day_number, fare_compliant  # noqa: E402

codes = [row[0] for row in world.AIRPORTS if row[0] not in ("HNL", "ANC")]
found = 0
for a in codes:
    for b in codes:
        if a == b or world.driving_miles(a, b) < 600:
            continue
        for start in range(3):
            out = date_of(day_number("2027-02-01") + start * 9)
            back = date_of(day_number(out) + 3)
            offers = world.offers_for(a, b, out, back)
            ok = [o.fare_cents for o in offers if fare_compliant(o)]
            trap = [o for o in offers if o.refundable and o.ticket.value == "ROUND_TRIP" and o.cabin.value == "ECONOMY"
                    and not ok]
            if trap:
                print(a, b, out, back, len(offers), [(o.offer_id, o.fare_cents) for o in trap])
                found += 1
        if found > 8:
            sys.exit()
