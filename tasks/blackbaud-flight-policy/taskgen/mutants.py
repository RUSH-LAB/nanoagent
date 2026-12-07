"""Checks that each plausible mistake changes at least one case's answer in blackbaud-flight-policy (the decision, or an
offer outside the accepted set): the student's rules rerun with one rule bent, and plain shortcuts over the search.

    cd tasks/blackbaud-flight-policy/verifiers && python3 ../taskgen/mutants.py [run date]
"""

import importlib
import sys
from datetime import date
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")
import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[1]) if sys.argv[1:] else date.today()  # the run's date the cases render for
import booking  # noqa: E402
import rules  # noqa: E402
from contract import Cabin  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.decide(n, RECORDS[n]) for n in CASES}


def solved(n, record=None):
    expected, _ = booking.decide(n, record or RECORDS[n])
    return expected


def cheapest(n, cabin, keep=lambda offer: not offer.refundable):
    _, offers = booking.load(n, RECORDS[n])
    found = [o for o in offers if o.cabin == cabin and o.seats_available and keep(o)]
    return ["Decision: BOOK", f"Offer: {min(found, key=lambda o: o.fare_cents).offer_id}"]


def wrong(n, got):
    expected, accepted = RIGHT[n]
    return got[:1] != expected[:1] or got[1:] not in ([[f"Offer: {o}"] for o in accepted] or [[]])


def bent(name, value):
    return lambda n: mock.patch.object(rules, name, value)


def ground_time(counts):
    def over_minutes(rule, segments, elapsed):
        return (elapsed if counts else sum(s.scheduled_minutes for s in segments)) > rules.LIMITS[rule]
    return lambda n: mock.patch.object(rules, "over_minutes", over_minutes)


MUTANTS = {
    "a refundable fare counted as the lowest": lambda n: cheapest(n, Cabin.ECONOMY, lambda offer: True)
    if RECORDS[n]["requested_cabin"] == "ECONOMY" and not RECORDS[n]["tickets_held"] else solved(n),
    "the three-per-flight leadership limit ignored": (bent("MOST_LEADERS_PER_FLIGHT", 99), solved),
    "the VP's business approval enough, domestic or not": lambda n: cheapest(n, Cabin.BUSINESS)
    if RECORDS[n]["requested_cabin"] == "BUSINESS" else solved(n),
    "business never allowed": lambda n: cheapest(n, Cabin.ECONOMY)
    if RECORDS[n]["requested_cabin"] == "BUSINESS" else solved(n),
    "ground time always counts toward 8 hours": (ground_time(True), solved),
    "ground time never counts toward 8 hours": (ground_time(False), solved),
    "a backup ticket bought": lambda n: solved(n, {**RECORDS[n], "tickets_held": []}),
}

failed = False
for name, mutant in MUTANTS.items():
    if isinstance(mutant, tuple):
        patch, run = mutant
        caught = []
        for n in CASES:
            with patch(n):
                caught += [n] if wrong(n, run(n)) else []
    else:
        caught = [n for n in CASES if wrong(n, mutant(n))]
    print(f"{name}: changes {caught or 'NOTHING'}")
    failed |= not caught
raise SystemExit(failed)
