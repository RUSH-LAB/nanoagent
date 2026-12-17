"""Use case 003 of yw251-cron-window-audit: Vixie cron DOM and DOW logical OR rule."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("003", "2026-06-01T00:00:00Z", "2026-06-20T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
