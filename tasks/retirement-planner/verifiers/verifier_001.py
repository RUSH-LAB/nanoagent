"""Use case 001 of retirement-planner: no rates given, so the defaults apply."""

from retire import answer, check_answer

# The facts as the prompt states them, money in cents and rates in basis points (None: not stated, default applies).
EXPECTED = answer(age=50, investments_cents=220000000, income_cents=20000000, expenses_cents=10000000, return_bps=None,
                  wage_bps=None, inflation_bps=None)


def check(run):
    return check_answer(run, EXPECTED)
