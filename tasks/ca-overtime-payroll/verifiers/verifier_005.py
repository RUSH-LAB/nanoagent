"""Use case 005 of ca-overtime-payroll: a dental office: exactly 40 hours, a split shift, a 12-hour day and an employee with no punches."""

from payroll import check_answer, expected

EXPECTED = expected("005")


def check(run):
    return check_answer(run, EXPECTED)
