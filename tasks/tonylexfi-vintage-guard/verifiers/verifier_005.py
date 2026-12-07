"""Verifier for tonylexfi-vintage-guard case 005: the releases current at 2024-12-06T13:30:00Z for ['payrolls'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-12-06T13:30:00Z"
SERIES = ['payrolls']
EXPECTED = answer("005", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
