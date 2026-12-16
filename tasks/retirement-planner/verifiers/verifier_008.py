"""Use case 008 of retirement-planner: a frozen salary against high inflation, so the goal is never reached by 100."""

from retire import check_answer, answer

EXPECTED = answer(age=55, investments_cents=64000000, income_cents=8800000, expenses_cents=6100000, return_bps=500, wage_bps=0, inflation_bps=400)


def check(run):
    return check_answer(run, EXPECTED)
