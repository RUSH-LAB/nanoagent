"""Verifier for tonylexfi-vintage-guard case 003: the releases current at 2025-02-12T22:00:00Z for ['payrolls'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2025-02-12T22:00:00Z"
SERIES = ['payrolls']
EXPECTED = answer("003", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
