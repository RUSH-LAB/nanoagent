from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("002", "electrical repairs")


def check(run):
    return compare(run, EXPECTED)
