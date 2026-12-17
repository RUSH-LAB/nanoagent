"""Use case 006 of yw251-cron-window-audit: zero-conflict clean window returning Conflicts: none."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("006", "2026-09-01T00:00:00Z", "2026-09-05T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
