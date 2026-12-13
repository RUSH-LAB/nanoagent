"""Use case 002 of ca-overtime-payroll: an overnight bakery with a Monday workweek: shifts split at midnight."""

from payroll import check_answer, expected

EXPECTED = expected("002", week_start="Monday")


def check(run):
    return check_answer(run, EXPECTED)
