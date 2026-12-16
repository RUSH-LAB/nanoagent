"""Use case 007 of retirement-planner: gross salary and take-home both mentioned; only the take-home counts."""

from retire import check_answer, answer

EXPECTED = answer(age=40, investments_cents=31000000, income_cents=9800000, expenses_cents=7000000, return_bps=700)


def check(run):
    return check_answer(run, EXPECTED)
