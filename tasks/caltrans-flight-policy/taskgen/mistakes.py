"""Checks that no caltrans case is degenerate: each plausible mistake, made as a change to the student's rules or
to a case's facts, changes the answer of at least one case. Run from tasks/caltrans-flight-policy/verifiers."""

import dataclasses
import importlib
import sys
from datetime import date

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")
import rundate  # noqa: E402

rundate.today = date.today()
import booking  # noqa: E402
import rules  # noqa: E402
from contract import Cabin, Purpose  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {case: importlib.import_module(f"verifier_{case}").RECORD for case in CASES}
RIGHT = {case: booking.expected(case, RECORDS[case]) for case in CASES}
original = {name: getattr(rules, name) for name in dir(rules)}


def answers(change_trip=None):
    got = {}
    for case in CASES:
        record = change_trip(RECORDS[case]) if change_trip else RECORDS[case]
        try:
            got[case] = booking.expected(case, record)
        except ValueError as error:
            got[case] = f"error: {error}"
    return got


def mistake(name, patches=None, change_trip=None):
    for attr, value in (patches or {}).items():
        setattr(rules, attr, value)
    try:
        got = answers(change_trip)
    finally:
        for attr in patches or {}:
            setattr(rules, attr, original[attr])
    changed = [case for case in CASES if got[case] != RIGHT[case] and not str(got[case]).startswith("error")]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


def sort_fares_with(scope_rule=None, sold_out_counts=False):
    def sort_fares(trip, seated, scope):
        return original["sort_fares"](trip, seated, scope_rule or scope)
    return sort_fares


def business_trip_seating_all(trip, offers, scope):
    return original["business_trip"](trip, [dataclasses.replace(o, seats_available=True) for o in offers], scope)


def contract_only(trip, seated, scope):
    fares = original["sort_fares"](trip, seated, scope)
    fares.update(allowed_nonref=[], unclear=[], allowed=fares["contract"])
    return fares


def in_state_any_carrier(trip, seated, scope):
    fares = original["sort_fares"](trip, seated, scope)
    fares.update(allowed_nonref=fares["allowed_nonref"] + fares["unclear"], unclear=[],
                 allowed=fares["allowed"] + fares["unclear"])
    return fares


def in_state_southwest_only(trip, seated, scope):
    fares = original["sort_fares"](trip, seated, scope)
    fares.update(unclear=[])
    return fares


def connections(ok):
    def change(trip):
        return dataclasses.replace(trip, connections_ok=ok)
    if ok:
        return change
    # A connection never taken: the cheapest nonstop allowed fare is booked.
    return None


def connections_never(fares):
    allowed = [o for o in fares["allowed"] if o.stops == 0]
    return rules.lowest(allowed, "nonstop"), None, []


results = [
    mistake("a sold-out fare counted", {"business_trip": business_trip_seating_all}),
    mistake("only the contract fares considered", {"sort_fares": contract_only}),
    mistake("an in-state fare of any airline below the contract fare simply allowed",
            {"sort_fares": in_state_any_carrier}),
    mistake("an in-state fare of another airline simply excluded", {"sort_fares": in_state_southwest_only}),
    mistake("the arrival time ignored", change_trip=lambda t: dataclasses.replace(t, must_arrive_by="")),
    mistake("any connection taken", change_trip=connections(True)),
    mistake("connections never taken", {"default_choice": connections_never}),
    mistake("a teleworker's trip to headquarters booked as business",
            change_trip=lambda t: dataclasses.replace(t, purpose_kind=Purpose.MEETING)
            if t.purpose_kind == Purpose.HEADQUARTERS_OFFICE_DAY else t),
    mistake("an out-of-state trip treated as in state",
            change_trip=lambda t: t if t.destination_region == "California" else dataclasses.replace(
                t, destination_region="California", destination=dataclasses.replace(t.destination, code="SFO"))),
]
assert Cabin  # imported for the record types
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
