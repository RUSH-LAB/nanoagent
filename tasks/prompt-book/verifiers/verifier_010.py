from script_history import check as compare
from script_history import expected

EXPECTED = expected("010", "ARTHUR")


def check(run):
    return compare(run, EXPECTED)
