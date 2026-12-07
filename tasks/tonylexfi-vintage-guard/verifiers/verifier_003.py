"""Verifier for tonylexfi-vintage-guard case 003: the releases current at 2026-03-03T14:00:00Z for ['cpi', 'retail_sales'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2026-03-03T14:00:00Z"
SERIES = ['cpi', 'retail_sales']
EXPECTED = answer("003", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
