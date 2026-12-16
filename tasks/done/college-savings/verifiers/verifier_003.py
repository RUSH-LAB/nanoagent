"""Use case 003 of college-savings: the first bill due now, more than the savings can carry."""

from plan import check_answer, expected

EXPECTED = expected(months=0, savings_cents=4000000, cost_cents=2200000, years=2, return_bps=300)


def check(run):
    return check_answer(run, EXPECTED)
