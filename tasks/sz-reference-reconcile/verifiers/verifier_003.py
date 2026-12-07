"""Use case 003 of sz-reference-reconcile: 2027-05."""

from recon import check_reconciliation, reconcile_lines

EXPECTED = reconcile_lines("003")


def check(run):
    return check_reconciliation(run, EXPECTED)
