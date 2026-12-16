from deposit import check as compare
from deposit import expected

EXPECTED = expected("003")


def check(run):
    return compare(run, EXPECTED)
