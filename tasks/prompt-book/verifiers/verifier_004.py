from script_history import check as compare
from script_history import expected

EXPECTED = expected("004", "VANE")


def check(run):
    return compare(run, EXPECTED)
