"""Checks that each plausible mistake changes some case's answer in fedex-office-flight-policy: the student's rules
rerun with one rule bent, and plain shortcuts over the search. python3 mutants.py <repo> (after export.py)."""

import dataclasses
import importlib
import json
import sys
from datetime import date
from pathlib import Path

OUT = Path(sys.argv[1]) / "tasks/fedex-office-flight-policy"
sys.path.insert(0, str(OUT / "verifiers"))
sys.path.insert(0, str(Path(sys.argv[1]) / "benchmark"))
import rundate  # noqa: E402

rundate.today = date.today()  # the cases' dates move with the run: any run date gives the same answers
import booking  # noqa: E402
import rules  # noqa: E402

CASES = sorted(p.stem for p in (OUT / "use-cases").glob("*.json"))
FACTS = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.decide(n, FACTS[n]) for n in CASES}


def offers(n):
    found = json.loads(json.dumps([dataclasses.asdict(o) for o in booking.load(n, FACTS[n])[1]], default=lambda e: e.value))
    return [o for o in found if o["seats_available"]]


def book_cheapest(found):
    return ["Decision: BOOK", f"Offer: {min(found, key=lambda o: o['fare_cents'])['offer_id']}"] if found else None


def wrong(n, got):
    expected, accepted = RIGHT[n]
    return got is not None and (got[0] != expected[0] or got[1:] not in ([[f"Offer: {o}"] for o in accepted] or [[]]))


def bent(name, value):
    kept = getattr(rules, name)
    setattr(rules, name, value)
    try:
        return [n for n in CASES if wrong(n, booking.decide(n, FACTS[n])[0])]
    finally:
        setattr(rules, name, kept)


caught = {
    "six hours exactly counted as more than 6": bent("LIMITS", {"international-business": 359}),
    "the nonstop asked for, despite the saving": [n for n in CASES if FACTS[n]["requested_routing"] == "NONSTOP" and wrong(
        n, book_cheapest([o for o in offers(n) if o["cabin"] == "ECONOMY" and o["stops"] == 0]))],
    "business when the flights add up to over 6 hours": [n for n in CASES if FACTS[n]["requested_cabin"] == "BUSINESS" and wrong(
        n, book_cheapest([o for o in offers(n) if o["cabin"] == "BUSINESS"
                          and sum(s["scheduled_minutes"] for s in o["segments"]) > 360]))],
    "first beside a colleague who may fly first": [n for n in CASES if FACTS[n]["requested_cabin"] == "FIRST" and wrong(
        n, book_cheapest([o for o in offers(n) if o["cabin"] == "FIRST"]))],
}
bad = False
for name, cases in caught.items():
    print(f"{name:45} {' '.join(cases) or 'NONE'}")
    bad |= not cases
sys.exit(1 if bad else 0)
