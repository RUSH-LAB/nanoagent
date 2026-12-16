"""Use case 009 of mortgage-payoff: a mid-term balance with odd cents and a small extra."""

from payoff import check_answer, answer

EXPECTED = answer(balance_cents=14789012, rate_bps=325, payment_cents=102933, extra_cents=7550)


def check(run):
    return check_answer(run, EXPECTED)
