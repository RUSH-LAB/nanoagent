from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("008", ["gluten"])


def check(run):
    return compare(run, EXPECTED)
