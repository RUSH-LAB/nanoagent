"""Use case 002 of degree-audit-checker: the student's seeded transcript 9 for cs-bs."""

from degree import audit, check_audit

EXPECTED = audit("002")


def check(run):
    return check_audit(run, EXPECTED)
