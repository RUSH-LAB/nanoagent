from traceback_forwards import check as compare
from traceback_forwards import expected

EXPECTED = expected("003", "annual general meeting")


def check(run):
    return compare(run, EXPECTED)
