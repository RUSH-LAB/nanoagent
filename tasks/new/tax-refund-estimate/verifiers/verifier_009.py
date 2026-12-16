"""Use case 009 of tax-refund-estimate: a short-term gain and a long-term loss, so none of the net gain is preferential."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="head", wages=8800000, withheld=600000, children=2, ordinary_dividends=60000, qualified_dividends=60000, short_term=400000, long_term=-150000)


def check(run):
    return check_answer(run, EXPECTED)
