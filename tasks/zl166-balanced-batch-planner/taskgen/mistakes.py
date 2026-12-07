"""Checks that no zl166-balanced-batch-planner case is degenerate: each plausible mistake gives a wrong answer on at
least one case. Run from tasks/zl166-balanced-batch-planner/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
CASES = {case: importlib.import_module(f"verifier_{case}") for case in ["001", "002", "003", "004", "005"]}


def greedy(items, count, order):
    """Each item, in ``order``, onto the batch with the least load so far: the heaviest load."""
    loads = [0] * count
    for _, weight in order(items):
        loads[loads.index(min(loads))] += weight
    return max(loads)


def contiguous(items, count):
    """The best split that keeps the items in their listed order."""
    weights = [weight for _, weight in items]

    def go(start, left):
        if left == 1:
            return sum(weights[start:])
        return min(max(sum(weights[start:end]), go(end, left - 1)) for end in range(start + 1, len(weights) - left + 2))
    return go(0, count)


MISTAKES = {
    "largest first onto the lightest batch": lambda items, count: greedy(items, count, lambda i: sorted(i, key=lambda x: -x[1])),
    "listed order onto the lightest batch": lambda items, count: greedy(items, count, list),
    "only splits that keep the listed order": contiguous,
    "the average, rounded up, reported as the heaviest": lambda items, count: -(-sum(w for _, w in items) // count),
}


def heaviest(module):
    return None if module.EXPECTED == ["No split"] else int(module.EXPECTED[-1].split()[1])


results = []
for name, mistake in MISTAKES.items():
    changed = [case for case, module in CASES.items()
               if heaviest(module) is not None and mistake(module.ITEMS, module.COUNT) != heaviest(module)]
    print(f"{name}: changes {changed or 'NOTHING'}")
    results.append(bool(changed))
# Fewer items than batches: a split leaving a batch empty instead of saying no split exists.
empty = [case for case, module in CASES.items() if len(module.ITEMS) < module.COUNT and module.EXPECTED == ["No split"]]
print(f"a batch left empty when there are fewer items than batches: changes {empty or 'NOTHING'}")
results.append(bool(empty))
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
