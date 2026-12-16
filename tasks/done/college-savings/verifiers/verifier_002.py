"""Use case 002 of college-savings: a budget that falls short, with the return and inflation given."""

from plan import check_answer, expected

EXPECTED = expected(months=66, savings_cents=1550000, cost_cents=3200000, years=4, return_bps=600, inflation_bps=500, budget_cents=60000)


def check(run):
    return check_answer(run, EXPECTED)
