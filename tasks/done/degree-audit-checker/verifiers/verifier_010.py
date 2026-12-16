"""Use case 010 of degree-audit-checker: a CS senior whose only Theory and Systems courses are also electives, so the electives fall short."""

from degree import audit, check_audit

EXPECTED = audit("010")


def check(run):
    return check_audit(run, EXPECTED)
