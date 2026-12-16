from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("001", "tap water")


def check(run):
    return compare(run, EXPECTED)
