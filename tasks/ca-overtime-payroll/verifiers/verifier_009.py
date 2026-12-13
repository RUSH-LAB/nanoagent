"""Use case 009 of ca-overtime-payroll: a bar: a Friday shift running past midnight puts work on all seven days of the week."""

from payroll import check_answer, expected

EXPECTED = expected("009")


def check(run):
    return check_answer(run, EXPECTED)
