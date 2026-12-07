"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/duplicate-bridge-scorer/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from unittest import mock

sys.path.insert(0, ".")
import bridge  # noqa: E402
import scores  # noqa: E402, F401

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}


def run(n):
    module = importlib.reload(importlib.import_module(f"verifier_{n}"))
    return module.EXPECTED


def flat_doubled(contract, undertricks, vulnerable):
    if contract.doubling == 0:
        return undertricks * (100 if vulnerable else 50)
    return undertricks * (200 if vulnerable else 100) * contract.doubling


MUTANTS = {
    "never vulnerable": dict(target="scores.rotation", new=lambda b: ("N", "None")),
    "always the vulnerability of boards 1-16 counted from 0": dict(target="scores.rotation", new=lambda b: ("N", bridge.VULNERABILITY_CYCLE[b % 16])),
    "boards past 16 not vulnerable": dict(target="scores.rotation", new=lambda b: bridge.rotation(b) if b <= 16 else ("N", "None")),
    "doubled undertricks flat": dict(target="bridge.penalty", new=flat_doubled),
    "matchpoints counted from the top": dict(target="scores.matchpoints", new=lambda s: [sum(o > x for o in s) + (s.count(x) - 1) / 2 for x in s]),
}
failed = False
for name, patch in MUTANTS.items():
    with mock.patch(patch["target"], new=patch["new"]):
        wrong = [n for n in CASES if run(n) != RIGHT[n]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
