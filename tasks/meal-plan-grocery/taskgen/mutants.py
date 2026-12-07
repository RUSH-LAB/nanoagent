"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/meal-plan-grocery/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from unittest import mock

sys.path.insert(0, ".")
import groceries  # noqa: E402
import rules  # noqa: E402
from contract import Family  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}
PLANS = {n: importlib.import_module(f"verifier_{n}").PLAN for n in CASES}
PANTRIES = {n: importlib.import_module(f"verifier_{n}").PANTRY for n in CASES}
ORIGINAL_TOTALS, ORIGINAL_STANDARD = rules.totals, rules.standard


def run(n):
    return sorted(groceries.expected(PLANS[n], PANTRIES[n]))


def water(amount, unit, units):
    family, value = ORIGINAL_STANDARD(amount, unit, units)
    return (Family.WEIGHT if family == Family.VOLUME else family), value


def zero_counts(meals, pantry, recipes, units):
    return ORIGINAL_TOTALS([type(m)(m.recipe, m.servings if int(m.servings) else "1") for m in meals], pantry, recipes, units)


MUTANTS = {
    "volume and weight meet at water": ("standard", water),
    "a zero-serving meal still cooked once": ("totals", zero_counts),
}
failed = False
for name, (target, new) in MUTANTS.items():
    with mock.patch.object(rules, target, new):
        wrong = [n for n in CASES if run(n) != sorted(RIGHT[n])]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
ORIGINAL_SHOPPING = rules.shopping


def flagged_bought(meals, pantry, recipes, units):
    items, flags = ORIGINAL_SHOPPING(meals, pantry, recipes, units)
    return items, []


with mock.patch.object(groceries, "shopping", flagged_bought):
    wrong = [n for n in CASES if run(n) != sorted(RIGHT[n])]
print(f"flags dropped: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
