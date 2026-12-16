"""Use case 006 of college-savings: a grandparent fifteen years out saving for a five-year program, with a return and a budget that falls short."""

from plan import check_answer, expected

EXPECTED = expected(months=180, savings_cents=250000, cost_cents=1800000, years=5, return_bps=700, budget_cents=40000)


def check(run):
    return check_answer(run, EXPECTED)
