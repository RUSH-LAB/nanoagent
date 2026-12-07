"""Checks that no case is degenerate: each plausible mistake, made as a change to the student's rules, changes the
answer of at least one case. Run from tasks/anixter-flight-policy/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
import booking  # noqa: E402
import rules  # noqa: E402
from contract import Cabin, Decision  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RECORDS = {case: importlib.import_module(f"verifier_{case}").RECORD for case in CASES}


def answers():
    return {case: booking.expected(case, RECORDS[case]) for case in CASES}


RIGHT = answers()
original = {name: getattr(rules, name) for name in dir(rules)}


def mistake(name, patches):
    for attr, value in patches.items():
        setattr(rules, attr, value)
    try:
        got = answers()
    except ValueError as error:
        got = {"error": str(error)}
    finally:
        for attr in patches:
            setattr(rules, attr, original[attr])
    changed = [case for case in CASES if got.get(case) != RIGHT[case]]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


def lowest_ignoring_preferred(trip, offers):
    low = rules.cheapest(rules.economy(offers))
    return sorted(low, key=lambda offer: offer.segments[0].depart_local)[:1], [], [], ""


def over_by(sum_or_each):
    def over(rule, offer):
        values = [segment.scheduled_minutes for segment in offer.segments]
        if rule == "coach-flight":
            return sum(values) > 300 if sum_or_each == "sum" else all(value > 300 for value in values)
        return original["over"](rule, offer)
    return over


def senior(verdict):
    def senior_approval(trip, subject):
        state = original["senior_approval"](trip, subject)
        return verdict if state == "unclear" else state
    return senior_approval


def extended_ignoring_cost(trip, offers):
    trip.extra_days_cost_cents, cost = 0, trip.extra_days_cost_cents
    try:
        return original["extended"](trip, offers)
    finally:
        trip.extra_days_cost_cents = cost


def companion_booked(trip, route):
    return rules.answer(Decision.BOOK, rules.lowest(trip, route), [], [], [], "")


def companion_refused(trip, route):
    return rules.refuse([], [], "")


results = [
    mistake("tie broken by the earliest flight, not the preferred airline",
            {"lowest_economy": lowest_ignoring_preferred}),
    mistake("a sold-out fare counted", {"economy": lambda offers: [o for o in offers if o.cabin == Cabin.ECONOMY]}),
    mistake("five hours read as the connection's total", {"over": over_by("sum")}),
    mistake("five hours read as each flight", {"over": over_by("each")}),
    mistake("US to Canada not excluded", {"EXCLUDED_FROM_US": set()}),
    mistake("a VP under the CFO counted as a senior executive", {"senior_approval": senior("valid")}),
    mistake("a VP under the CFO not counted", {"senior_approval": senior("not_authorized")}),
    mistake("the later return's extra hotel and meals left out", {"extended": extended_ignoring_cost}),
    mistake("a non-employee with a business reason booked without sign-off", {"companion": companion_booked}),
    mistake("a non-employee with a business reason refused", {"companion": companion_refused}),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
