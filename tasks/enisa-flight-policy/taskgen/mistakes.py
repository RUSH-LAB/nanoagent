"""Checks that each plausible shortcut changes some enisa-flight-policy case's answer. Run from the worktree after export.py:
python3 mistakes.py"""

import dataclasses
import importlib
import json
import sys
from pathlib import Path

OUT = Path.cwd() / "tasks/enisa-flight-policy"
sys.path.insert(0, str(OUT / "verifiers"))
import booking  # noqa: E402


def cheapest(offers):
    return min(offers, key=lambda o: o["fare_cents"])["offer_id"] if offers else None


def economy(offers, refundable=False):
    return [o for o in offers if o["cabin"] == "ECONOMY" and o["refundable"] == refundable and o["seats_available"]]


def in_time(trip, offers):
    return [o for o in offers if not trip["must_land_by"] or o["segments"][-1]["arrive_local"] <= trip["must_land_by"]]


SHORTCUTS = {
    "the cheapest economy fare, whatever else": lambda t, f, o: ("BOOK", cheapest(economy(o))),
    "the arrival limit ignored": lambda t, f, o: ("BOOK", cheapest(economy(o))) if f["requested_cabin"] == "ECONOMY" else None,
    "under 800 km by rail flown anyway": lambda t, f, o: ("BOOK", cheapest(in_time(t, economy(o)))) if 0 < 2 * t["rail_km"] < 800 else None,
    "a changeable fare given because it was asked for": lambda t, f, o: ("BOOK", cheapest(economy(o, True))) if f["wants_changeable_fare"] else None,
    "the nonstop booked because it was asked for": lambda t, f, o: ("BOOK", cheapest([x for x in economy(o) if x["stops"] == 0])) if f["prefers_nonstop"] else None,
    "business on the journey's total flying time": lambda t, f, o: (
        "BOOK", cheapest([x for x in o if x["cabin"] == "BUSINESS" and x["flying_minutes"] >= 240])) if f["requested_cabin"] == "BUSINESS" else None,
}

caught = {name: [] for name in SHORTCUTS}
for n in sorted(p.stem for p in (OUT / "use-cases").glob("*.json")):
    verifier = importlib.import_module(f"verifier_{n}")
    decision = verifier.EXPECTED[0].removeprefix("Decision: ")
    trip = verifier.RECORD
    offers = json.loads(json.dumps([dataclasses.asdict(o) for o in booking.load(n, trip)[1]], default=lambda e: e.value))
    for name, shortcut in SHORTCUTS.items():
        got = shortcut(trip, trip, offers)
        if got and (got[0] != decision or got[1] not in verifier.ACCEPTED):
            caught[name].append(n)
for name, cases in caught.items():
    print(f"{name:52} caught by {', '.join(cases) or 'NONE'}")
    assert cases, name
