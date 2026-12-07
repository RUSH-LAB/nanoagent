"""Use case 004 of degree-audit-checker: the student's seeded transcript 94 for data-science-ba."""

from degree import audit, check_audit

EXPECTED = audit("004")


def check(run):
    return check_audit(run, EXPECTED)
