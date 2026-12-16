"""Use case 008 of yw251-sla-credit-audit: custom credit tiers and ROUND_HALF_UP half-cent tie-breaking."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("008", 2026, 9)


def check(run):
    return check_audit(run, EXPECTED)
