"""Use case 001 of ca-overtime-payroll: a cafe's week: daily overtime and a salaried manager who punched in."""

from payroll import check_answer, expected

EXPECTED = expected("001")


def check(run):
    return check_answer(run, EXPECTED)
