"""Use case 010 of college-savings: seven years and three months away, only inflation given, so the return takes its default."""

from plan import check_answer, expected

EXPECTED = expected(months=87, savings_cents=2150000, cost_cents=2850000, years=4, inflation_bps=600, budget_cents=45000)


def check(run):
    return check_answer(run, EXPECTED)
