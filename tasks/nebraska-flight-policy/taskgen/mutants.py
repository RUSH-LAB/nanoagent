"""Checks that each plausible mistake changes at least one case's answer (the decision, or an offer outside the
accepted set).

    cd tasks/nebraska-flight-policy/verifiers && python3 ../taskgen/mutants.py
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
from contract import Approver, Cabin, Passenger, RequestKind, SignOff, SignOffSubject  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {n: importlib.import_module(f"verifier_{n}").RECORD for n in CASES}
RIGHT = {n: booking.key(n, RECORDS[n]) for n in CASES}


def solved(n, record=None):
    decision, accepted = booking.key(n, record or RECORDS[n])
    return decision, accepted[0] if accepted else None


def cheapest(n):
    offers = [o for o in booking.read_offers(n) if o.cabin == Cabin.ECONOMY and o.seats_available]
    return min(offers, key=lambda o: o.fare_cents).offer_id


def changed(n, **fields):
    return solved(n, dataclasses.replace(RECORDS[n], **fields))


def vice_chancellor(n):
    extra = SignOff(Approver.VICE_CHANCELLOR_BUSINESS_FINANCE, "x", SignOffSubject.TRAVEL_ABROAD, "", "2026-11-16")
    return changed(n, sign_offs=[*RECORDS[n].sign_offs, extra])


def outside_fare(n):
    record = RECORDS[n]
    if not record.wants_to_book_outside:
        return solved(n)
    number = record.outside_fares[0].flight_number
    return "BOOK", next(o.offer_id for o in booking.read_offers(n) if o.segments[0].flight_number == number)


MUTANTS = {
    "a blanket authorization covers any trip": lambda n: changed(n, trip_request=dataclasses.replace(
        RECORDS[n].trip_request, kind=RequestKind.SINGLE_TRIP)),
    "travel abroad needs no further approval": vice_chancellor,
    "the lowest fare whatever it lands": lambda n: changed(n, must_arrive_by=""),
    "the fare seen elsewhere bought": outside_fare,
    "a companion booked like the employee": lambda n: changed(n, passenger=Passenger.EMPLOYEE, accompanies=""),
    "the lowest economy fare booked outright": lambda n: ("BOOK", cheapest(n)),
}


def differs(n, got):
    decision, offer = got
    return decision != RIGHT[n][0] or (offer not in RIGHT[n][1] if RIGHT[n][1] else offer is not None)


failed = False
for name, mutant in MUTANTS.items():
    wrong = [n for n in CASES if differs(n, mutant(n))]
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
        if differs(n, got):
            wrong.append(n)
print(f"sold-out fares bookable: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
