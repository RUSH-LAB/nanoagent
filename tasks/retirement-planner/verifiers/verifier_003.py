"""Use case 003 of retirement-planner: already enough: retire now."""

from retire import answer, check_answer

# The facts as the prompt states them, money in cents and rates in basis points (None: not stated, default applies).
EXPECTED = answer(age=61, investments_cents=152000000, income_cents=7800000, expenses_cents=5950000, return_bps=500,
                  wage_bps=0, inflation_bps=250)


def check(run):
    return check_answer(run, EXPECTED)
