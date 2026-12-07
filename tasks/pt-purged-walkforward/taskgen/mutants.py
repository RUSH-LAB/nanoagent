"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/pt-purged-walkforward/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import json
import sys
from unittest import mock

sys.path.insert(0, ".")
import folds  # noqa: E402
import logic  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def variant(gap_after_validation=True, embargo=True, step="test", tail=False, purge=True):
    def solve(x):
        answer, offset, n = [], 0, len(x["sessions"])
        gap = (x["label_horizon"] if purge else 0) + (x["embargo"] if embargo else 0)
        while True:
            t = offset + x["train_size"]
            v = t + gap
            end_v = v + x["validation_size"]
            test = end_v + (gap if gap_after_validation else 0)
            end = test + x["test_size"]
            if end > n and not (tail and test < n):
                break
            answer.append({"train": x["sessions"][offset:t], "validation": x["sessions"][v:end_v],
                           "test": x["sessions"][test:min(end, n)]})
            if end >= n:
                break
            offset += x["test_size"] if step == "test" else x["train_size"]
        return {"folds": answer}
    return solve


def run(n):
    name = next(iter(json.load(open(f"../use-cases/{n}.json"))["files"]))
    return folds.expected(n, name, V[n].TRAIN, V[n].VALIDATION, V[n].TEST, V[n].HORIZON, V[n].EMBARGO)


MUTANTS = {
    "one gap only, before validation": variant(gap_after_validation=False),
    "the embargo left out": variant(embargo=False),
    "the label horizon not purged": variant(purge=False),
    "stepping by the training window": variant(step="train"),
    "an incomplete last fold kept": variant(tail=True),
}
assert all(run(n) == V[n].EXPECTED for n in CASES)
failed = False
for name, solve in MUTANTS.items():
    with mock.patch.object(folds, "solve", solve):
        wrong = [n for n in CASES if run(n) != V[n].EXPECTED]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
with mock.patch.object(folds, "solve", lambda x: logic.solve({**x, "sessions": x["sessions"][:-1]})):
    wrong = [n for n in CASES if run(n) != V[n].EXPECTED]
print(f"the last session never used (end < total): changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
