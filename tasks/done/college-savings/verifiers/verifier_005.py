"""Use case 005 of college-savings: enrollment 18 months out, so costs inflate at months 12 and 24 only."""

from plan import check_answer, expected

EXPECTED = expected(months=18, savings_cents=500000, cost_cents=950000, years=2, return_bps=450, inflation_bps=300, budget_cents=25000)


def check(run):
    return check_answer(run, EXPECTED)
