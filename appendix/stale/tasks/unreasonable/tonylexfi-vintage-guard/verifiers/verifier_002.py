"""Verifier for tonylexfi-vintage-guard case 002: the releases current at 2024-09-25T00:00:00Z for ['housing_starts'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-09-25T00:00:00Z"
SERIES = ['housing_starts']
EXPECTED = answer("002", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
