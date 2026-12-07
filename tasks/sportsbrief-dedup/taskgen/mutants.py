"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/sportsbrief-dedup/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from fractions import Fraction
from unittest import mock

sys.path.insert(0, ".")
import rules  # noqa: E402
import stories  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}
ORIGINAL_PAIRS, ORIGINAL_DUPLICATES = rules.pairs, rules.duplicates


def run(n):
    return stories.expected(n, V[n].SIZE, V[n].THRESHOLD)


def numbers_ignored(reports, size):
    return [{**pair, "same_numbers": True} for pair in ORIGINAL_PAIRS(reports, size)]


def most_similar(reports, found, threshold):
    """A redundant story said to copy its most similar earlier story, not the earliest."""
    redundant, kept = ORIGINAL_DUPLICATES(reports, found, threshold)
    for entry in redundant:
        best = max((p for p in found if p["second"] == entry["report"] and rules.qualifies(p, threshold)),
                   key=lambda p: Fraction(p["shared"], p["total"]))
        entry["duplicate_of"] = best["first"]
    return redundant, kept


def only_originals(reports, found, threshold):
    """A story counted only against stories that are not themselves duplicates."""
    redundant, kept = ORIGINAL_DUPLICATES(reports, found, threshold)
    copies = {entry["report"] for entry in redundant}
    return ORIGINAL_DUPLICATES(reports, [p for p in found if p["first"] not in copies], threshold)


failed = False
for name, target, new in (("the numbers check skipped", "pairs", numbers_ignored),
                          ("the most similar story named, not the earliest", "duplicates", most_similar),
                          ("copies of copies missed", "duplicates", only_originals),
                          ("3-word shingles whatever was asked", "pairs", lambda reports, size: ORIGINAL_PAIRS(reports, 3))):
    with mock.patch.object(stories, target, new):
        wrong = [n for n in CASES if run(n) != V[n].EXPECTED]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
