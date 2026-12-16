"""Use case 010 of yw251-sla-credit-audit: enterprise 6-service December 2025 audit mixing every rule."""

from sla import check_audit, compute_audit

EXPECTED = compute_audit("010", 2025, 12)


def check(run):
    return check_audit(run, EXPECTED)
