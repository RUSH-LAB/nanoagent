"""Use case 001 of sz-reference-reconcile: 2027-03."""

from recon import check_reconciliation, reconcile_lines

EXPECTED = reconcile_lines("001")


def check(run):
    return check_reconciliation(run, EXPECTED)
