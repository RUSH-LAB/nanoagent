"""Use case 009 of college-savings: the first bill due now and savings that already cover all four years."""

from plan import check_answer, expected

EXPECTED = expected(months=0, savings_cents=11000000, cost_cents=2600000, years=4, return_bps=400, budget_cents=20000)


def check(run):
    return check_answer(run, EXPECTED)
