from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("007", "community potluck")


def check(run):
    return compare(run, EXPECTED)
