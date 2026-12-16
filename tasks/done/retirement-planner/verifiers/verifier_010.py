"""Use case 010 of retirement-planner: a terse request close to the goal, every rate given."""

from retire import check_answer, answer

EXPECTED = answer(age=38, investments_cents=110000000, income_cents=12000000, expenses_cents=6000000, return_bps=700, wage_bps=250, inflation_bps=300)


def check(run):
    return check_answer(run, EXPECTED)
