"""Use case 005 of yw251-sla-credit-audit: excluded causes, unknown services, and zero/negative duration rows."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("005", 2026, 3)


def check(run):
    return check_audit(run, EXPECTED)
