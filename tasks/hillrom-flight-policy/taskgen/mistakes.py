"""Checks that no hillrom-flight-policy case is degenerate: each plausible mistake, a change to the facts or the
policy's numbers the solver reads, changes at least one case's answer. Run from the task's verifiers/."""

import dataclasses
import importlib
import sys

sys.path.insert(0, ".")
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


assert all(solved(case) == MODULES[case].EXPECTED for case in CASES)
results = [
    mistake("the requested nonstop always booked", constants={"ROUTING": {False: (120, 10**9), True: (180, 10**9)}}),
    mistake("a saving of exactly $250 read as too little", constants={"ROUTING": {False: (120, 25_001), True: (180, 100_000)}}),
    mistake("a refundable fare exactly $150 dearer allowed", constants={"REFUNDABLE_MARGIN_CENTS": 15_001}),
    mistake("the refundable fare always booked when asked for", constants={"REFUNDABLE_MARGIN_CENTS": 10**9}),
    mistake("class judged on the total flying time", constants={"TABLE": {**rules.TABLE, "VP": (rules.Cabin.BUSINESS,) * 3}}),
    mistake("the loyalty airline booked at an equal fare", change=lambda r: {"preferred_airlines": []}),
    mistake("colleagues on the flight ignored", change=lambda r: {"colleagues": []}),
    mistake("the traveller left out of the officer count", constants={"MOST_OFFICERS_TOGETHER": 3}),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
