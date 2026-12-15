"""Use case 008 of mortgage-payoff: a payment below the interest even with the extra, so neither schedule pays off."""

from payoff import check_answer, answer

EXPECTED = answer(balance_cents=25000000, rate_bps=800, payment_cents=150000, extra_cents=10000)


def check(run):
    return check_answer(run, EXPECTED)
