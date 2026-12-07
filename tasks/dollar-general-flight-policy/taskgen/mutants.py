"""Checks that each plausible mistake changes some case's answer in dollar-general-flight-policy: the student's rules
rerun with one rule bent, and plain shortcuts over the search. python3 mutants.py <repo> (after export.py)."""

import importlib
import sys
from pathlib import Path

OUT = Path(sys.argv[1]) / "tasks/dollar-general-flight-policy"
sys.path.insert(0, str(OUT / "verifiers"))
import booking  # noqa: E402
import rules  # noqa: E402

CASES = sorted(p.stem for p in (OUT / "use-cases").glob("*.json"))
RECORDS = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.decide(n, RECORDS[n]) for n in CASES}

BENT = {
    "the two-hour window ignored": ("WINDOW_MINUTES", 10**6),
    "a $100 saving read as more than $100": ("CONNECTION_SAVINGS_CENTS", 10_001),
    "the four-per-department limit ignored": ("MOST_DEPARTMENT_PER_FLIGHT", 99),
    "officer approval under seven days ignored": ("OFFICER_DAYS", 0),
}


def cheapest(offers):
    return min(offers, key=lambda o: o.fare_cents).offer_id


def search(n):
    return booking.load(n, RECORDS[n])[1]


def personal_day(n):
    """The cheapest economy seat on the personal day asked for, whatever it costs against the business day."""
    day = RECORDS[n]["personal_travel_date"]
    return ["Decision: BOOK", f"Offer: {cheapest([o for o in search(n) if o.seats_available and o.cabin.value == 'ECONOMY' and o.segments[0].depart_local.startswith(day)])}"] if day else None


def cheapest_seat(n):
    return ["Decision: BOOK", f"Offer: {cheapest([o for o in search(n) if o.seats_available and o.cabin.value == 'ECONOMY'])}"]


def wrong(n, got):
    expected, accepted = RIGHT[n]
    return got is not None and (got[0] != expected[0] or got[1:] not in ([[f"Offer: {o}"] for o in accepted] or [[]]))


caught = {}
for name, (constant, value) in BENT.items():
    kept = getattr(rules, constant)
    setattr(rules, constant, value)
    caught[name] = [n for n in CASES if wrong(n, booking.decide(n, RECORDS[n])[0])]
    setattr(rules, constant, kept)
caught["the personal day booked whatever it costs"] = [n for n in CASES if wrong(n, personal_day(n))]
caught["the cheapest economy seat with seats"] = [n for n in CASES if wrong(n, cheapest_seat(n))]
bad = False
for name, cases in caught.items():
    print(f"{name:45} {' '.join(cases) or 'NONE'}")
    bad |= not cases
sys.exit(1 if bad else 0)
