"""Use case 005 of sz-reference-reconcile: 2027-07."""

from recon import check_reconciliation, reconcile_lines

EXPECTED = reconcile_lines("005")


def check(run):
    return check_reconciliation(run, EXPECTED)
