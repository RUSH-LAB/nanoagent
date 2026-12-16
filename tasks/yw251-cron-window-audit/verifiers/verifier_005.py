"""Use case 005 of yw251-cron-window-audit: disabled and allow_in_blackout jobs excluded from counts and conflicts."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("005", "2026-08-10T00:00:00Z", "2026-08-14T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
