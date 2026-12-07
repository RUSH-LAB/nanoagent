"""Checks that no dndi-flight-policy case is degenerate: each plausible mistake, a change to the facts or the
handbook's numbers the solver reads, changes at least one case's answer. Run from tasks/dndi-flight-policy/verifiers.
The cases' dates move with the run, so this checks them as a run today would give them."""

import dataclasses
import datetime
import importlib
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")
import rundate  # noqa: E402

rundate.today = datetime.date.today()
import booking  # noqa: E402
import rules  # noqa: E402
from contract import Cabin, Routing  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}


def cheapest_in_cabin(record, offers):
    """Book the cheapest seat in the cabin asked for, reading no rule."""
    pool = [o for o in offers if o.cabin == record.requested_cabin and o.seats_available]
    best = min(pool, key=lambda o: o.fare_cents)
    return ["Decision: BOOK", f"Offer: {best.offer_id}"]


def preferred(record, offers):
    """Book what the traveller prefers: the nonstop, or the cheapest in the cabin."""
    pool = [o for o in offers if o.cabin == Cabin.ECONOMY and (record.requested_routing != Routing.NONSTOP or not o.stops)]
    if record.requested_cabin != Cabin.ECONOMY:
        pool = [o for o in offers if o.cabin == record.requested_cabin]
    best = min(pool, key=lambda o: o.fare_cents)
    return ["Decision: BOOK", f"Offer: {best.offer_id}"]


def solved(case, change=None, constants=None, answer=None):
    record = MODULES[case].RECORD
    if change:
        record = dataclasses.replace(record, **change(record))
    if answer:
        return answer(record, booking.read_offers(case))
    saved = {name: getattr(rules, name) for name in constants or {}}
    for name, value in (constants or {}).items():
        setattr(rules, name, value)
    try:
        return booking.expected(case, record)
    except ValueError as error:
        return [f"not modelled: {error}"]
    finally:
        for name, value in saved.items():
            setattr(rules, name, value)


def mistake(name, **options):
    changed = [case for case in CASES if solved(case, **options) != MODULES[case].EXPECTED]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(solved(case) == MODULES[case].EXPECTED for case in CASES)
results = [
    mistake("the cheapest seat in the cabin asked for", answer=cheapest_in_cabin),
    mistake("the traveller's preference followed", answer=preferred),
    mistake("colleagues on the same flight ignored", change=lambda r: {"travelling_with": []}),
    mistake("the traveller left out of the count on the routing", constants={"MOST_ON_ONE_ROUTING": 6}),
    mistake("a connection within four hours read as too long", constants={"MARGIN_MINUTES": 239}),
    mistake("premium economy at 6 hours or more", constants={"LIMITS": {**rules.LIMITS, "premium-economy": 359}}),
    mistake("the EUR 5,000 ticket approval ignored", constants={"TICKET_LIMIT_CENTS": 10**9}),
    mistake("the train ignored", change=lambda r: {"train_minutes": 0, "train_arrives_in_time": False}),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
