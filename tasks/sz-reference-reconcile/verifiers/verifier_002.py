"""Use case 002 of sz-reference-reconcile: 2027-04."""

from recon import check_reconciliation, reconcile_lines

EXPECTED = reconcile_lines("002")


def check(run):
    return check_reconciliation(run, EXPECTED)
