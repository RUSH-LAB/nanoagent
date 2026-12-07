"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/prereq-semester-planner/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys

sys.path.insert(0, ".")
import planner  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def greedy(n, stop=False, order=None, same_term=False):
    """Plans each term from the courses ready, with one mistake; a blocked catalog plans to "stuck"."""
    catalog = planner.courses(n)
    credits = {c.code: c.credits for c in catalog}
    semesters, done = [], []
    while len(done) < len(catalog):
        term, total, growing = [], 0, True
        while growing:
            growing = False
            have = set(done) | (set(term) if same_term else set())
            ready = [c.code for c in catalog if c.code not in done and c.code not in term and set(c.prereqs) <= have]
            for code in (order(ready, credits) if order else ready):
                if total + credits[code] <= V[n].CAP:
                    term.append(code)
                    total += credits[code]
                    if same_term:
                        growing = True
                        break
                elif stop:
                    break
        if not term:
            return ["stuck"]
        semesters.append(term)
        done += term
    return [f"Semester {i}: {', '.join(t)}" for i, t in enumerate(semesters, 1)]


MUTANTS = {
    "stop at the first course that does not fit": lambda n: greedy(n, stop=True),
    "largest courses first": lambda n: greedy(n, order=lambda ready, credits: sorted(ready, key=lambda c: -credits[c])),
    "a prerequisite taken in the same term": lambda n: greedy(n, same_term=True),
}
failed = False
for name, mutant in MUTANTS.items():
    wrong = [n for n in CASES if mutant(n) != V[n].EXPECTED]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
