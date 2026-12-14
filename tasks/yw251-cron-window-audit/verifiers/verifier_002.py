"""Use case 002 of yw251-cron-window-audit: duration spillover vs exact endpoint touching."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("002", "2026-05-04T00:00:00Z", "2026-05-07T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
