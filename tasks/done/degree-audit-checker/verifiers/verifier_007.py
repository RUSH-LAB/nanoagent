"""Use case 007 of degree-audit-checker: an economics senior with intermediate macro taken pass/fail, a C- and a D+ in quantitative courses, and the social science breadth met with a P and a D."""

from degree import audit, check_audit

EXPECTED = audit("007")


def check(run):
    return check_audit(run, EXPECTED)
