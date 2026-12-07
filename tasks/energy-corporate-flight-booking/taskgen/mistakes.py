"""Checks that no energy-corporate-flight-booking case is degenerate: each plausible mistake, a change to the facts
or the policy's numbers the solver reads, changes at least one case's answer. Run from the task's verifiers/."""

import dataclasses
import importlib
import sys
from datetime import date

sys.path.insert(0, ".")
sys.path.insert(0, "../../../benchmark")
import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
import booking  # noqa: E402
import rules  # noqa: E402
from contract import FamilyStatus, TicketType  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}


def solved(case, change=None, constants=None, compliant=None):
    trip = MODULES[case].TRIP
    if change:
        trip = dataclasses.replace(trip, **change(trip))
    saved = {name: getattr(rules, name) for name in constants or {}}
    saved_fare = rules.fare_compliant
    for name, value in (constants or {}).items():
        setattr(rules, name, value)
    if compliant:
        rules.fare_compliant = compliant
    try:
        return booking.expected(case, trip)
    finally:
        for name, value in saved.items():
            setattr(rules, name, value)
        rules.fare_compliant = saved_fare


def mistake(name, **options):
    changed = [case for case in CASES if not set(solved(case, **options)) <= set(MODULES[case].EXPECTED)]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(solved(case) == MODULES[case].EXPECTED for case in CASES)
results = [
    mistake("the cheapest option, whatever its ticket or fare", compliant=lambda offer: True),
    mistake("two one-way tickets accepted", compliant=lambda offer: offer.cabin.value == "ECONOMY" and not offer.refundable),
    mistake("refundable fares accepted", compliant=lambda offer: offer.ticket is TicketType.ROUND_TRIP and offer.cabin.value == "ECONOMY"),
    mistake("28 days between visits for everyone", constants={"VISIT_GAP_DAYS": {FamilyStatus.SINGLE: 28, FamilyStatus.UNACCOMPANIED: 28}}),
    mistake("exactly 14 days ahead read as too short", constants={"ADVANCE_DAYS": 15}),
    mistake("no visit yet read as no limit", change=lambda t: {"days_since_previous_visit": 10**4} if not t.last_home_visit else {}),
    mistake("13 days ahead read as enough", constants={"ADVANCE_DAYS": 13}),
    mistake("the assignment's length without its first day", change=lambda t: {"assignment_days": t.assignment_days - 1}),
    mistake("the return day not checked against the assignment's end", change=lambda t: {"assignment_end": "2099-12-31"}),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
