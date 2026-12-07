"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/holiday-deadline/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from unittest import mock

sys.path.insert(0, ".")
import days  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}
ORIGINAL_DEADLINE = days.deadline


def run(n):
    importlib.reload(importlib.import_module("deadlines"))
    return importlib.reload(importlib.import_module(f"verifier_{n}")).EXPECTED


def start_counts(start, business_days, closed):
    return ORIGINAL_DEADLINE(days.from_days(days.to_days(start) - 1), business_days, closed)


MUTANTS = {
    "nationwide holidays only": lambda types, nationwide, regions, region: "Public" in types and nationwide,
    "every regional holiday counts": lambda types, nationwide, regions, region: "Public" in types,
    "any type counts": lambda types, nationwide, regions, region: nationwide or region in regions,
    "public or bank counts": lambda types, nationwide, regions, region: bool({"Public", "Bank"} & set(types))
    and (nationwide or region in regions),
}
failed = False
for name, new in MUTANTS.items():
    with mock.patch.object(days, "applies", new):
        wrong = [n for n in CASES if run(n) != RIGHT[n]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
with mock.patch.object(days, "deadline", start_counts):
    wrong = [n for n in CASES if run(n) != RIGHT[n]]
print(f"the start day counts: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
