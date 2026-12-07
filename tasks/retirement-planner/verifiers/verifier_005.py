"""Use case 005 of retirement-planner: saving too little for returns to catch up: never by 100."""

from retire import answer, check_answer

# The facts as the prompt states them, money in cents and rates in basis points (None: not stated, default applies).
EXPECTED = answer(age=30, investments_cents=4000000, income_cents=6000000, expenses_cents=5700000, return_bps=200,
                  wage_bps=300, inflation_bps=300)


def check(run):
    return check_answer(run, EXPECTED)
