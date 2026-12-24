"""Use case 007 of yw251-cron-window-audit: single run overlapping multiple windows plus same-timestamp job tie-break."""

from cron_audit import audit_cron, check_cron

EXPECTED = audit_cron("007", "2026-10-12T00:00:00Z", "2026-10-15T00:00:00Z")


def check(run):
    return check_cron(run, EXPECTED)
