"""Verifier for tonylexfi-vintage-guard case 002: the releases current at 2026-09-25T00:00:00Z for ['jobs', 'permits'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2026-09-25T00:00:00Z"
SERIES = ['jobs', 'permits']
EXPECTED = answer("002", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
