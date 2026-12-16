"""Use case 006 of degree-audit-checker: a CS senior who retook Linear Algebra for their GPA and did worse the second time, with exactly 120 credits."""

from degree import audit, check_audit

EXPECTED = audit("006")


def check(run):
    return check_audit(run, EXPECTED)
