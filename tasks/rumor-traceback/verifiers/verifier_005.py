from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("005", "eye check-up camp")


def check(run):
    return compare(run, EXPECTED)
