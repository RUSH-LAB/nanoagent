"""Verifier for tonylexfi-vintage-guard case 005: the releases current at 2026-11-06T13:30:00Z for ['claims', 'payrolls'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2026-11-06T13:30:00Z"
SERIES = ['claims', 'payrolls']
EXPECTED = answer("005", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
