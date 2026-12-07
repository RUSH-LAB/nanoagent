"""Checks that no ontario-travel-flight-policy case is degenerate: each plausible mistake, a change to the facts or the
directive's rules the solver reads, changes at least one case's answer. Run from the task's verifiers/."""

import dataclasses
import importlib
import sys
from datetime import date

sys.path[:0] = [".", "../../../benchmark"]
import rundate  # noqa: E402

rundate.today = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()  # the run's date
import booking  # noqa: E402
import rules  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}


def solved(case, change=None, constants=None):
    record = MODULES[case].RECORD
    if change:
        record = dataclasses.replace(record, **change(record))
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


def own_name_dropped(record):
    """The traveller's own sign-off read as someone else's."""
    return {"sign_offs": [dataclasses.replace(s, name=s.name + " (office)") for s in record.sign_offs]}


A = rules.Approver
assert all(solved(case) == MODULES[case].EXPECTED for case in CASES)
results = [
    mistake("an assistant deputy minister may approve business class",
            constants={"BUSINESS_APPROVERS": (A.DEPUTY_MINISTER, A.CEO, A.ASSISTANT_DEPUTY_MINISTER)}),
    mistake("approving one's own business class allowed", change=own_name_dropped),
    mistake("the arrival time ignored", constants={"in_time": lambda trip, offers: (offers, False)}),
    mistake("a manager may approve any trip",
            constants={"CHARTS": {**rules.CHARTS, rules.OrganizationKind.MINISTRY: (
                {**rules.MINISTRY_CHART, rules.R.EMPLOYEE: (A.MANAGER_SUPERVISOR,) * 3}, rules.Clause.CHART_MINISTRIES)}}),
    mistake("a contractor's travel paid whatever the contract says",
            change=lambda r: {"contract_covers_travel_costs": r.traveller_role == rules.R.CONSULTANT}),
    mistake("the business class asked for always booked", constants={"BUSINESS_APPROVERS": tuple(A)}),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
