from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("009", ["eggs", "milk"])


def check(run):
    return compare(run, EXPECTED)
