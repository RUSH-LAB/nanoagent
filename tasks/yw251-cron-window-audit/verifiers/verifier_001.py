"""Use case 001 of yw251-cron-window-audit: basic 7-day week with direct overlaps."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("001", "2026-04-01T00:00:00Z", "2026-04-08T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
