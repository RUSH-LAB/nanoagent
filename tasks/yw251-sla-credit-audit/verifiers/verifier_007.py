"""Use case 007 of yw251-sla-credit-audit: exact rational boundary equality (1296s vs 1297s vs 2592s in 30-day month)."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("007", 2026, 4)


def check(run):
    return check_audit(run, EXPECTED)
