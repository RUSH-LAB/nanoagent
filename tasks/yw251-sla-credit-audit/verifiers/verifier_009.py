"""Use case 009 of yw251-sla-credit-audit: unsorted CSV, touching adjacent intervals, and 50% severe tier."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("009", 2026, 8)


def check(run):
    return check_audit(run, EXPECTED)
