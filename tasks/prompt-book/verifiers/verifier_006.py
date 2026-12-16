from script_history import check as compare
from script_history import expected

EXPECTED = expected("006", "FELIX")


def check(run):
    return compare(run, EXPECTED)
