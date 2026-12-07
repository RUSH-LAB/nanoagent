"""Use case 001 of degree-audit-checker: the student's seeded transcript 4 for cs-bs."""

from degree import audit, check_audit

EXPECTED = audit("001")


def check(run):
    return check_audit(run, EXPECTED)
