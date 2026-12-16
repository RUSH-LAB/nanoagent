"""Use case 003 of yw251-sla-credit-audit: month-boundary straddling incidents clipped to January 2026."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("003", 2026, 1)


def check(run):
    return check_audit(run, EXPECTED)
