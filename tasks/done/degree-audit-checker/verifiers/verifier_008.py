"""Use case 008 of degree-audit-checker: a data science senior with three STAT modeling courses and no other machine learning course, so Statistical Learning has to go to Machine Learning."""

from degree import audit, check_audit

EXPECTED = audit("008")


def check(run):
    return check_audit(run, EXPECTED)
