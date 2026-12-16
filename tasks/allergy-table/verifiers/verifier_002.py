from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("002", ["peanuts"])


def check(run):
    return compare(run, EXPECTED)
