"""Use case 001 of tax-refund-estimate: a single filer with wages and a little interest."""

from tax import check_answer, estimate

# The facts as the prompt states them, money in cents (anything it doesn't mention is zero).
EXPECTED = estimate(status="single", wages=5840000, withheld=615000, interest=21200)


def check(run):
    return check_answer(run, EXPECTED)
