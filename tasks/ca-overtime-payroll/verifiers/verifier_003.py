"""Use case 003 of ca-overtime-payroll: a catering week: the seventh consecutive day and weekly overtime on regular hours only."""

from payroll import check_answer, expected

EXPECTED = expected("003")


def check(run):
    return check_answer(run, EXPECTED)
