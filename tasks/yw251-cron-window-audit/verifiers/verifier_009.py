"""Use case 009 of yw251-cron-window-audit: audit-end half-open boundary with spillover past audit_end."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("009", "2026-11-01T00:00:00Z", "2026-11-03T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
