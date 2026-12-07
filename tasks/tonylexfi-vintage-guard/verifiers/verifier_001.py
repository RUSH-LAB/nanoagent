"""Verifier for tonylexfi-vintage-guard case 001: the releases current at 2026-10-02T12:30:00Z for ['jobs', 'permits'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2026-10-02T12:30:00Z"
SERIES = ['jobs', 'permits']
EXPECTED = answer("001", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
