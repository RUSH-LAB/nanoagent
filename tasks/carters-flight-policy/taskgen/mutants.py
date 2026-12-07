"""Checks that each plausible mistake gives a wrong answer in at least one case.

    cd tasks/carters-flight-policy/verifiers && PYTHONPATH=.:../../../benchmark python3 ../taskgen/mutants.py

The cases' dates move with the run, so this checks them as a run today would give them.
"""

import datetime
import importlib

import rundate

rundate.today = datetime.date.today()

from booking import key, read_offers  # noqa: E402


def lowest(offers, cabin="ECONOMY", seated=True, refundable=False, where=None):
    pool = [o for o in offers if o.cabin.value == cabin and (o.seats_available or not seated) and o.refundable == refundable
            and (where is None or o.segments[-1].destination == where)]
    return min(pool, key=lambda o: o.fare_cents).offer_id


def requested(n, offers, record):
    """Gives the traveller exactly what they asked for: their airport, their cabin, a nonstop if wanted."""
    if record.requested_cabin.value == "BUSINESS":
        return ("BOOK", lowest(offers, "BUSINESS"))
    if record.prefers_nonstop:
        return ("BOOK", min((o for o in offers if o.seats_available and o.stops == 0 and o.cabin.value == "ECONOMY"), key=lambda o: o.fare_cents).offer_id)
    return ("BOOK", lowest(offers, where=record.destination.code))


MUTANTS = {
    "the lowest economy fare, always booked": lambda n, offers, record: ("BOOK", lowest(offers)),
    "sold-out options count": lambda n, offers, record: ("BOOK", lowest(offers, seated=False)),
    "what the traveller asked for": requested,
    "refundable fares count": lambda n, offers, record: ("BOOK", min((o for o in offers if o.seats_available and o.cabin.value == "ECONOMY"), key=lambda o: o.fare_cents).offer_id),
}

failed = False
for name, mutant in MUTANTS.items():
    wrong = []
    for n in ["001", "002", "003", "004", "005"]:
        record = importlib.import_module(f"verifier_{n}").RECORD
        decision, accepted = key(n, record)
        got = mutant(n, read_offers(n), record)
        if got[0] != decision or got[1] not in accepted:
            wrong.append(n)
    print(f"{name}: wrong in {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
