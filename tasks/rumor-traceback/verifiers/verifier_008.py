from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("008", "gym opens at")


def check(run):
    return compare(run, EXPECTED)
