from deposit import check as compare
from deposit import expected

EXPECTED = expected("008")


def check(run):
    return compare(run, EXPECTED)
