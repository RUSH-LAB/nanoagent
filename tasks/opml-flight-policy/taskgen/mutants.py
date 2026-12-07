"""Checks that each plausible mistake changes some case's answer in opml-flight-policy: the student's rules rerun with
one rule bent, and plain shortcuts over the search. .venv/bin/python mutants.py <repo> [run date] (after gen.py)."""

import importlib
import shutil
import sys
from datetime import date
from pathlib import Path

OUT = Path(sys.argv[1]) / "tasks/opml-flight-policy"
sys.path[:0] = [str(OUT / "verifiers"), str(Path(sys.argv[1]) / "benchmark")]
import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[2]) if sys.argv[2:] else date.today()  # the run's date the cases render for
import booking  # noqa: E402
import rules  # noqa: E402

CASES = sorted(p.stem for p in (OUT / "use-cases").glob("*.json"))
RECORD = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.decide(n, RECORD[n]) for n in CASES}
US = rules.US_CARRIERS


def book_cheapest(n, keep):
    found = [o for o in booking.load(n, RECORD[n])[1] if o.seats_available and keep(o)]
    return ["Decision: BOOK", f"Offer: {min(found, key=lambda o: o.fare_cents).offer_id}"] if found else None


def wrong(n, got):
    expected, accepted = RIGHT[n]
    return got is not None and (got[0] != expected[0] or got[1:] not in ([[f"Offer: {o}"] for o in accepted] or [[]]))


def shortcut(keep, when=lambda n: True):
    return [n for n in CASES if when(n) and wrong(n, book_cheapest(n, keep))]


def bent(name, value):
    kept = getattr(rules, name)
    setattr(rules, name, value)
    try:
        return [n for n in CASES if wrong(n, booking.decide(n, RECORD[n])[0])]
    finally:
        setattr(rules, name, kept)


flexible = lambda o: o.cabin.name == "ECONOMY" and o.refundable  # noqa: E731
caught = {
    "a saver fare: the cheapest economy, refundable or not": shortcut(lambda o: o.cabin.name == "ECONOMY"),
    "any carrier on a USAID project": shortcut(flexible, lambda n: RECORD[n]["funder"] == "USAID"),
    "a US carrier's saver fare on a USAID project": shortcut(lambda o: o.cabin.name == "ECONOMY" and o.carrier in US,
                                                             lambda n: RECORD[n]["funder"] == "USAID"),
    "the cabin asked for, without the contract allowing it": shortcut(
        lambda o: o.cabin.name == "PREMIUM_ECONOMY", lambda n: RECORD[n]["requested_cabin"] == "PREMIUM_ECONOMY"),
    "the nonstop asked for, over its budget": shortcut(lambda o: flexible(o) and o.stops == 0,
                                                       lambda n: RECORD[n]["wants_nonstop"]),
    "a subcontract ending before the trip ignored": shortcut(flexible, lambda n: RECORD[n]["passenger"] == "SUBCONTRACTOR"),
    "a request exactly five days ahead counted as late": bent("LEAD_DAYS", 6),
}
bad = False
for name, cases in caught.items():
    print(f"{name:58} {' '.join(cases) or 'NONE'}")
    bad |= not cases
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
sys.exit(1 if bad else 0)
