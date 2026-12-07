"""Use case 004 of sz-reference-reconcile: 2027-06."""

from recon import check_reconciliation, reconcile_lines

EXPECTED = reconcile_lines("004")


def check(run):
    return check_reconciliation(run, EXPECTED)
