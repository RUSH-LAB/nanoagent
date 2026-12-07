"""Use case 002 of retirement-planner: every rate given."""

from retire import answer, check_answer

# The facts as the prompt states them, money in cents and rates in basis points (None: not stated, default applies).
EXPECTED = answer(age=34, investments_cents=18500000, income_cents=13200000, expenses_cents=8400000, return_bps=600,
                  wage_bps=300, inflation_bps=300)


def check(run):
    return check_answer(run, EXPECTED)
