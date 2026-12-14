"""Use case 004 of yw251-sla-credit-audit: leap-year February 2024 where 29 vs 28 days changes the credit tier."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("004", 2024, 2)


def check(run):
    return check_audit(run, EXPECTED)
