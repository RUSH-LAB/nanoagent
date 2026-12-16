from script_history import check as compare
from script_history import expected

EXPECTED = expected("005", "NELL")


def check(run):
    return compare(run, EXPECTED)
