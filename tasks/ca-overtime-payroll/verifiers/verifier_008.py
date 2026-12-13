"""Use case 008 of ca-overtime-payroll: a hotel: a 13-hour day after 40 regular hours, overnight audits split at midnight and a day with two meal breaks."""

from payroll import check_answer, expected

EXPECTED = expected("008")


def check(run):
    return check_answer(run, EXPECTED)
