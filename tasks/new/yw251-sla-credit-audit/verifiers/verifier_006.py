"""Use case 006 of yw251-sla-credit-audit: zero-credit month with maintenance and sub-threshold blips."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("006", 2026, 6)


def check(run):
    return check_audit(run, EXPECTED)
