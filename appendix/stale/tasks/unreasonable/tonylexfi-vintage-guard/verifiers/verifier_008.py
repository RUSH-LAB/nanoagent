"""Verifier for tonylexfi-vintage-guard case 008: the releases current at 2024-03-01T00:00:00Z for ['retail_sales'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-03-01T00:00:00Z"
SERIES = ['retail_sales']
EXPECTED = answer("008", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
