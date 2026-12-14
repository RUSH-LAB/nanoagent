"""Use case 008 of yw251-cron-window-audit: leap-year February 29 firing and nonexistent February 31 skipped."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("008", "2024-02-28T00:00:00Z", "2024-03-02T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
