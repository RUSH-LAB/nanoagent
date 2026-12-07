"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/receipt-top-item/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from decimal import Decimal

sys.path.insert(0, ".")
from receipts import RECEIPTS, amount, net  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def unit(item):
    how = item[1]
    return Decimal(how[1] if how[0] == "each" else how[2])


def next_item_cost(items):
    """Each discount taken off the item printed under it instead of the one above."""
    return {item[0]: amount(item[1]) - (Decimal(items[i - 1][2][1]) / 100 if i and items[i - 1][2] else 0)
            for i, item in enumerate(items)}


def top(items, rank, cost=net):
    item = max(items, key=rank)
    return item[0], cost(item)


MUTANTS = {
    "the highest unit price": lambda items: top(items, unit),
    "the largest quantity": lambda items: top(items, lambda item: (item[1][1] if item[1][0] == "qty" else 1, net(item))),
    "discounts left out": lambda items: top(items, lambda item: amount(item[1]), lambda item: amount(item[1])),
    "a discount taken off the next item": lambda items: top(items, lambda item: next_item_cost(items)[item[0]],
                                                            lambda item: next_item_cost(items)[item[0]]),
    "the first item": lambda items: (items[0][0], net(items[0])),
    "the last item": lambda items: (items[-1][0], net(items[-1])),
}
failed = False
for name, pick in MUTANTS.items():
    wrong = []
    for n in CASES:
        item, cost = pick(RECEIPTS[n]["items"])
        if [f"Item: {item}", f"Cost: {cost:.2f}"] != V[n].EXPECTED:
            wrong.append(n)
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
