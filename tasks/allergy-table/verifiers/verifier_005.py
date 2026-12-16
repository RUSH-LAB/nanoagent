from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("005", ["soya"])


def check(run):
    return compare(run, EXPECTED)
