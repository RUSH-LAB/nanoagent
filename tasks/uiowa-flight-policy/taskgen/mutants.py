"""Checks that each plausible mistake changes some case's answer in uiowa-flight-policy: plain shortcuts over the
search, each compared with the student's answer. .venv/bin/python mutants.py <repo> (after gen.py). The cases' dates
move with the run, so this checks them as a run today would give them."""

import datetime
import importlib
import shutil
import sys
from pathlib import Path

OUT = Path(sys.argv[1]) / "tasks/uiowa-flight-policy"
sys.path[:0] = [str(OUT / "verifiers"), str(Path(sys.argv[1]) / "benchmark")]
import rundate  # noqa: E402

rundate.today = datetime.date.today()
import booking  # noqa: E402

CASES = sorted(p.stem for p in (OUT / "use-cases").glob("*.json"))
RECORD = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.decide(n, RECORD[n]) for n in CASES}


def book_cheapest(n, keep):
    found = [o for o in booking.load(n, RECORD[n])[1] if o.seats_available and keep(n, o)]
    return ["Decision: BOOK", f"Offer: {min(found, key=lambda o: o.fare_cents).offer_id}"] if found else None


def wrong(n, got):
    expected, accepted = RIGHT[n]
    return got is not None and (got[0] != expected[0] or got[1:] not in ([[f"Offer: {o}"] for o in accepted] or [[]]))


def shortcut(keep):
    return [n for n in CASES if wrong(n, book_cheapest(n, keep))]


def lands_in_time(n, o):
    return not RECORD[n].get("must_arrive_by") or o.segments[-1].arrive_local <= RECORD[n]["must_arrive_by"]


caught = {
    "the cheapest fare in the cabin asked for": shortcut(lambda n, o: o.cabin.name == RECORD[n]["requested_cabin"]),
    "the cheapest coach fare, whenever it lands": shortcut(lambda n, o: o.cabin.name == "ECONOMY"),
    "the cheapest coach fare that lands in time, booked straight away": shortcut(
        lambda n, o: o.cabin.name == "ECONOMY" and lands_in_time(n, o)),
}
bad = False
for name, cases in caught.items():
    print(f"{name:66} {' '.join(cases) or 'NONE'}")
    bad |= not cases
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
sys.exit(1 if bad else 0)
