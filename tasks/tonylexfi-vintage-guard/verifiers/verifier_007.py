"""Verifier for tonylexfi-vintage-guard case 007: the releases current at 2024-07-15T14:00:00Z for ['work_stoppages', 'job_openings'] (vintage.py)."""

from vintage import answer, check_answer

CUTOFF = "2024-07-15T14:00:00Z"
SERIES = ['work_stoppages', 'job_openings']
EXPECTED = answer("007", CUTOFF, SERIES)


def check(run):
    return check_answer(run, EXPECTED)
