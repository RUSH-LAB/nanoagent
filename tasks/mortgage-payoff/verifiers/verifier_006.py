"""Use case 006 of mortgage-payoff: a small last balance the regular payment clears in one month, so the extra saves nothing."""

from payoff import check_answer, answer

EXPECTED = answer(balance_cents=118045, rate_bps=375, payment_cents=125000, extra_cents=50000)


def check(run):
    return check_answer(run, EXPECTED)
