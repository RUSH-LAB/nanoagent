"""Use case 004 of sz-reference-reconcile: the month before the run's (written for 2027-06)."""

from recon import check_reconciliation, reconcile_lines
from rundate import today

EXPECTED = reconcile_lines("004", today)


def check(run):
    return check_reconciliation(run, EXPECTED)
