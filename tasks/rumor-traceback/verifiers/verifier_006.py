from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("006", "transformer replacement")


def check(run):
    return compare(run, EXPECTED)
