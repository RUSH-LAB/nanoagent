"""Use case 010 of mortgage-payoff: a statement total that includes escrow, of which only the principal and interest counts."""

from payoff import check_answer, answer

EXPECTED = answer(balance_cents=26840000, rate_bps=525, payment_cents=148213, extra_cents=30000)


def check(run):
    return check_answer(run, EXPECTED)
