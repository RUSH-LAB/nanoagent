from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("010", ["crustaceans", "nuts"])


def check(run):
    return compare(run, EXPECTED)
