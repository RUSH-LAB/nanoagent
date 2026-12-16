"""Use case 003 of tax-refund-estimate: head of household with one child."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="head", wages=4780000, withheld=290000, children=1)


def check(run):
    return check_answer(run, EXPECTED)
