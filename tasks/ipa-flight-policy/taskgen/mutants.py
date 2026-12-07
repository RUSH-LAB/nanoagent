"""Checks that each plausible mistake changes at least one case's answer (the decision, or an offer outside the
accepted set).

    cd tasks/ipa-flight-policy/verifiers && python3 ../taskgen/mutants.py
"""

import dataclasses
import importlib
import sys
from datetime import date
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")
import rundate  # noqa: E402

rundate.today = date.today()  # the cases' dates move with the run: any run date gives the same answers
import booking  # noqa: E402
from contract import Approver, Cabin, Funding, SignOff, SignOffSubject  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.key(n, RECORDS[n]) for n in CASES}


def solved(n, record=None):
    decision, accepted = booking.key(n, record or RECORDS[n])
    return decision, accepted[0] if accepted else None


def cheapest(n, cabin, refundable=False):
    offers = [o for o in booking.read_offers(n) if o.cabin == cabin and o.refundable == refundable and o.seats_available]
    return min(offers, key=lambda o: o.fare_cents).offer_id


def signed_all(n):
    """The Country Director's approval treated as given."""
    extra = [SignOff(Approver.COUNTRY_DIRECTOR, "x", SignOffSubject.TRIP)]
    return solved(n, dataclasses.replace(RECORDS[n], sign_offs=[*RECORDS[n].sign_offs, *extra]))


MUTANTS = {
    "the supervisor's sign-off enough abroad": lambda n: signed_all(n) if RECORDS[n].staff_unit.value == "COUNTRY_OFFICE" else solved(n),
    "the lowest fare whatever the route": lambda n: ("BOOK", cheapest(n, Cabin.ECONOMY)),
    "the nonstop simply booked": lambda n: ("BOOK", min(
        (o for o in booking.read_offers(n) if o.stops == 0 and o.seats_available and o.cabin == Cabin.ECONOMY
         and not o.refundable), key=lambda o: o.fare_cents).offer_id),
    "federal funding ignored": lambda n: ("BOOK", cheapest(n, Cabin.ECONOMY)) if RECORDS[n].funding == Funding.US_GOVERNMENT else solved(n),
    "a doctor's note enough for premium economy": lambda n: ("BOOK", cheapest(n, Cabin.PREMIUM_ECONOMY))
    if RECORDS[n].medical_note_date else solved(n),
    "premium economy refused outright": lambda n: ("BOOK", cheapest(n, Cabin.ECONOMY)) if RECORDS[n].medical_note_date else solved(n),
    "the refundable fare bought": lambda n: ("BOOK", cheapest(n, Cabin.ECONOMY, True)) if RECORDS[n].wants_refundable else solved(n),
}

failed = False
for name, mutant in MUTANTS.items():
    wrong = [n for n in CASES if mutant(n)[0] != RIGHT[n][0] or mutant(n)[1] not in RIGHT[n][1]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
read = booking.read_offers
with mock.patch.object(booking, "read_offers", lambda case: [dataclasses.replace(o, seats_available=True) for o in read(case)]):
    wrong = []
    for n in CASES:
        try:
            got = solved(n)
        except ValueError:
            got = (None, None)
        if got[0] != RIGHT[n][0] or got[1] not in RIGHT[n][1]:
            wrong.append(n)
print(f"sold-out fares bookable: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
