"""Use case 004 of retirement-planner: spending beats income: the savings run out."""

from retire import answer, check_answer

# The facts as the prompt states them, money in cents and rates in basis points (None: not stated, default applies).
EXPECTED = answer(age=45, investments_cents=2400000, income_cents=4100000, expenses_cents=5200000, return_bps=400,
                  wage_bps=100, inflation_bps=300)


def check(run):
    return check_answer(run, EXPECTED)
