from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("003", ["nuts", "peanuts"])


def check(run):
    return compare(run, EXPECTED)
