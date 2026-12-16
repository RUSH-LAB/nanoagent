from script_history import check as compare
from script_history import expected

EXPECTED = expected("002", "OWEN")


def check(run):
    return compare(run, EXPECTED)
