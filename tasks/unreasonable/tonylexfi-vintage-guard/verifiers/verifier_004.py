"""Verifier for tonylexfi-vintage-guard case 004: the releases current at 2024-12-31T23:59:59Z for ['housing_starts'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-12-31T23:59:59Z"
SERIES = ['housing_starts']
EXPECTED = answer("004", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
