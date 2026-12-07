"""Verifier for tonylexfi-vintage-guard case 001: the releases current at 2024-10-04T12:30:00Z for ['housing_starts', 'payrolls'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-10-04T12:30:00Z"
SERIES = ['housing_starts', 'payrolls']
EXPECTED = answer("001", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
