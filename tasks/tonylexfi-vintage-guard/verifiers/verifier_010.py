"""Verifier for tonylexfi-vintage-guard case 010: the releases current at 2024-11-01T12:30:00Z for ['payrolls'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-11-01T12:30:00Z"
SERIES = ['payrolls']
EXPECTED = answer("010", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
