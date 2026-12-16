"""Use case 002 of yw251-sla-credit-audit: overlapping alerts on the same service requiring interval merging."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("002", 2026, 5)


def check(run):
    return check_audit(run, EXPECTED)
