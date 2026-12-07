"""Checks that each plausible mistake changes at least one case's answer (the decision, or an offer outside the
accepted set).

    cd tasks/fsd-africa-flight-policy/verifiers && python3 ../taskgen/mutants.py
"""

import dataclasses
import importlib
import sys
from unittest import mock

sys.path.insert(0, ".")
import booking  # noqa: E402
import rules  # noqa: E402
from contract import Cabin, Purpose  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.key(n, RECORDS[n]) for n in CASES}


def changed(n, decision, offer):
    want_decision, accepted = RIGHT[n]
    return decision != want_decision or (offer not in accepted)


def cheapest_any(seated, cabin, refundable=False):
    offers = [o for o in seated if o.cabin == cabin and o.refundable == refundable and o.seats_available]
    return min(offers, key=lambda o: o.fare_cents).offer_id


def solved(n, record=None):
    decision, accepted = booking.key(n, record or RECORDS[n])
    return decision, accepted[0] if accepted else None


MUTANTS = {
    "business whenever the flight is over 7 hours": lambda n: solved(n, dataclasses.replace(RECORDS[n], job_grade=9))
    if RECORDS[n].requested_cabin == Cabin.BUSINESS and RECORDS[n].role.value == "STAFF" else solved(n),
    "training treated as ordinary work": lambda n: solved(n, dataclasses.replace(RECORDS[n], purpose_kind=Purpose.PROGRAMME_WORK))
    if RECORDS[n].purpose_kind == Purpose.TRAINING_COURSE else solved(n),
    "a director within Africa simply flies business": lambda n: ("BOOK", cheapest_any(booking.read_offers(n), Cabin.BUSINESS))
    if RECORDS[n].role.value == "NON_EXECUTIVE_DIRECTOR" else solved(n),
    "a director within Africa simply flies economy": lambda n: ("BOOK", cheapest_any(booking.read_offers(n), Cabin.ECONOMY))
    if RECORDS[n].role.value == "NON_EXECUTIVE_DIRECTOR" else solved(n),
    "colleagues on the flight ignored": lambda n: solved(n, dataclasses.replace(RECORDS[n], colleagues_booked=[])),
    "one approval enough for a flexible fare": lambda n: ("BOOK", solved(n)[1]) if RECORDS[n].wants_flexible_fare else solved(n),
    "flexible fare declined, cheapest fixed fare held": lambda n: ("HOLD", cheapest_any(booking.read_offers(n), Cabin.ECONOMY))
    if RECORDS[n].wants_flexible_fare else solved(n),
}


def cheapest_itinerary(trip, offers):
    open_offers = [o for o in offers if not rules.group_full(trip, o)]
    return rules.cheapest(open_offers), [], False


def sold_out_bookable(n):
    with mock.patch.object(booking, "read_offers", lambda case: [dataclasses.replace(o, seats_available=True)
                                                                  for o in READ(case)]):
        return solved(n)


READ = booking.read_offers

failed = False
for name, mutant in MUTANTS.items():
    wrong = [n for n in CASES if changed(n, *mutant(n))]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
with mock.patch.object(rules, "direct_choice", cheapest_itinerary):
    wrong = [n for n in CASES if changed(n, *solved(n))]
print(f"cheapest fare, direct or not: changes {wrong or 'NOTHING'}")
failed |= not wrong
wrong = [n for n in CASES if changed(n, *sold_out_bookable(n))]
print(f"sold-out fares bookable: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
