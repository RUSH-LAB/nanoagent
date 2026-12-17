"""Use case 002 of tax-refund-estimate: a joint return with three children whose credit outruns the tax, so part comes back refundable."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="joint", wages=6100000, withheld=210000, children=3)


def check(run):
    return check_answer(run, EXPECTED)
