from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("010", "gas pipeline leak")


def check(run):
    return compare(run, EXPECTED)
