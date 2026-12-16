"""Verifier for tonylexfi-vintage-guard case 006: the releases current at 2024-08-01T11:00:00Z for ['uk_payrolled_employees', 'uk_claimant_count'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-08-01T11:00:00Z"
SERIES = ['uk_payrolled_employees', 'uk_claimant_count']
EXPECTED = answer("006", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
