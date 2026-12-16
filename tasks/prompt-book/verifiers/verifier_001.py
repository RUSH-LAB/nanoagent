from script_history import check as compare
from script_history import expected

EXPECTED = expected("001", "MRS PRATT")


def check(run):
    return compare(run, EXPECTED)
