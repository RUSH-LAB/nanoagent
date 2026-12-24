"""Use case 001 of yw251-sla-credit-audit: standard 30-day month with qualifying outage and planned maintenance."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("001", 2026, 4)


def check(run):
    return check_audit(run, EXPECTED)
