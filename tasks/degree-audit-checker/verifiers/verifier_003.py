"""Use case 003 of degree-audit-checker: the student's seeded transcript 10 for data-science-ba."""

from degree import audit, check_audit

EXPECTED = audit("003")


def check(run):
    return check_audit(run, EXPECTED)
