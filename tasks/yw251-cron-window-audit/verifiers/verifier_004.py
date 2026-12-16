"""Use case 004 of yw251-cron-window-audit: Sunday 0 and 7 equivalence and stepped ranges."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("004", "2026-07-04T00:00:00Z", "2026-07-07T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
