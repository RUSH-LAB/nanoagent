from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("004", ["mustard"])


def check(run):
    return compare(run, EXPECTED)
