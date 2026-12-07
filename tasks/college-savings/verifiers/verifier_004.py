"""Use case 004 of college-savings: savings that already cover everything, under a small budget."""

from plan import check_answer, expected

EXPECTED = expected(months=36, savings_cents=9000000, cost_cents=2000000, years=4, budget_cents=10000)


def check(run):
    return check_answer(run, EXPECTED)
