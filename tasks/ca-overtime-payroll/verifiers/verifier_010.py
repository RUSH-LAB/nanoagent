"""Use case 010 of ca-overtime-payroll: a landscaping crew's busy week: one worker on all seven days, two with the same last name and a long day."""

from payroll import check_answer, expected

EXPECTED = expected("010")


def check(run):
    return check_answer(run, EXPECTED)
