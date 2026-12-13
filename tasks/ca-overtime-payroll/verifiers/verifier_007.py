"""Use case 007 of ca-overtime-payroll: a gym: weekly overtime on a six-day week, and four ten-hour days that reach 40 hours without weekly overtime."""

from payroll import check_answer, expected

EXPECTED = expected("007")


def check(run):
    return check_answer(run, EXPECTED)
