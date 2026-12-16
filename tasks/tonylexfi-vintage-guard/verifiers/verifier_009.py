"""Verifier for tonylexfi-vintage-guard case 009: the releases current at 2024-03-08T13:30:00Z for ['payrolls', 'avg_hourly_earnings_cents'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-03-08T13:30:00Z"
SERIES = ['payrolls', 'avg_hourly_earnings_cents']
EXPECTED = answer("009", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
