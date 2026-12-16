"""Use case 009 of degree-audit-checker: a computer science junior thinking of switching, audited against the economics requirements."""

from degree import audit, check_audit

EXPECTED = audit("009")


def check(run):
    return check_audit(run, EXPECTED)
