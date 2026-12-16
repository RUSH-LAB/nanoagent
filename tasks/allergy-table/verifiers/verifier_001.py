from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("001", ["mustard", "sesame"])


def check(run):
    return compare(run, EXPECTED)
