"""Use case 006 of ca-overtime-payroll: a care home's kitchen with a Wednesday workweek: seven days in a row across two workweeks earn no seventh-day pay."""

from payroll import check_answer, expected

EXPECTED = expected("006", week_start="Wednesday")


def check(run):
    return check_answer(run, EXPECTED)
