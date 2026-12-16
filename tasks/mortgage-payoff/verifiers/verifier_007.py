"""Use case 007 of mortgage-payoff: a new 30-year loan with a large extra payment that halves the term."""

from payoff import check_answer, answer

EXPECTED = answer(balance_cents=42500000, rate_bps=675, payment_cents=275654, extra_cents=100000)


def check(run):
    return check_answer(run, EXPECTED)
