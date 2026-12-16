"""Use case 005 of degree-audit-checker: the student's seeded transcript 8 for cs-bs."""

from degree import audit, check_audit

EXPECTED = audit("005")


def check(run):
    return check_audit(run, EXPECTED)
