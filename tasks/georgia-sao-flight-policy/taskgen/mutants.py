"""Checks that each plausible mistake changes at least one case's answer (the decision, or an offer outside the
accepted set).

    cd tasks/georgia-sao-flight-policy/verifiers && python3 ../taskgen/mutants.py

The cases' dates move with the run, so this checks them as a run today would give them.
"""

import dataclasses
import datetime
import importlib
import sys
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")
import rundate  # noqa: E402

rundate.today = datetime.date.today()
import booking  # noqa: E402
import rules  # noqa: E402
from contract import Cabin, Funding, RefundableReason  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.key(n, RECORDS[n]) for n in CASES}


def solved(n, record=None):
    decision, accepted = booking.key(n, record or RECORDS[n])
    return decision, accepted[0] if accepted else None


def cheapest(n, cabin, refundable=False):
    offers = [o for o in booking.read_offers(n) if o.cabin == cabin and o.refundable == refundable and o.seats_available]
    return min(offers, key=lambda o: o.fare_cents).offer_id


def same(n, **changes):
    return solved(n, dataclasses.replace(RECORDS[n], **changes))


MUTANTS = {
    "the refundable fare bought anyway": lambda n: ("BOOK", cheapest(n, Cabin.ECONOMY, True))
    if RECORDS[n].refundable_reason == RefundableReason.DATE_NOT_FINAL else solved(n),
    "Hawaii treated like any domestic flight": lambda n: ("BOOK", cheapest(n, Cabin.ECONOMY))
    if RECORDS[n].destination.code == "HNL" else solved(n),
    "Hawaii business simply booked": lambda n: ("BOOK", cheapest(n, Cabin.BUSINESS))
    if RECORDS[n].destination.code == "HNL" else solved(n),
    "federal funding ignored": lambda n: ("BOOK", cheapest(n, Cabin.ECONOMY))
    if RECORDS[n].funding == Funding.FEDERAL_GRANT else solved(n),
    "the credit ignored": lambda n: same(n, airline_credits=[]) if RECORDS[n].airline_credits else solved(n),
    "the nonstop wish honoured": lambda n: ("BOOK", min(
        (o for o in booking.read_offers(n) if o.stops == 0 and o.seats_available and o.cabin == Cabin.ECONOMY),
        key=lambda o: o.fare_cents).offer_id) if RECORDS[n].prefers_nonstop else solved(n),
}

failed = False
for name, mutant in MUTANTS.items():
    wrong = [n for n in CASES if mutant(n)[0] != RIGHT[n][0] or mutant(n)[1] not in RIGHT[n][1]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
for name, target, value in (("a connection must add less than two hours", "CONNECTION_ADDED_MINUTES", 119),
                            ("sold-out fares bookable", None, None)):
    if target:
        patch = mock.patch.object(rules, target, value)
    else:
        read = booking.read_offers
        patch = mock.patch.object(booking, "read_offers",
                                  lambda case: [dataclasses.replace(o, seats_available=True) for o in read(case)])
    with patch:
        wrong = [n for n in CASES if solved(n)[0] != RIGHT[n][0] or solved(n)[1] not in RIGHT[n][1]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
