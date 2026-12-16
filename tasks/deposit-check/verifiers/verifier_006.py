from deposit import check as compare
from deposit import expected

EXPECTED = expected("006")


def check(run):
    return compare(run, EXPECTED)
