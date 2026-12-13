"""Use case 004 of ca-overtime-payroll: a two-week period at an auto shop: each workweek on its own and a double-time day."""

from payroll import check_answer, expected

EXPECTED = expected("004")


def check(run):
    return check_answer(run, EXPECTED)
