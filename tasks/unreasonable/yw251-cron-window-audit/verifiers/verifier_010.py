"""Use case 010 of yw251-cron-window-audit: comprehensive 10-day 8-job audit mixing all cron and blackout rules."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("010", "2026-12-01T00:00:00Z", "2026-12-11T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
