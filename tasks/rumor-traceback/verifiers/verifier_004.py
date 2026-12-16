from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("004", "brown indie dog")


def check(run):
    return compare(run, EXPECTED)
