"""Use case 005 of tax-refund-estimate: a capital loss larger than $3,000, of which only $3,000 counts."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="single", wages=6650000, withheld=740000, short_term=-200000, long_term=-520000)


def check(run):
    return check_answer(run, EXPECTED)
