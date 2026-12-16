from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("009", "pipeline work")


def check(run):
    return compare(run, EXPECTED)
