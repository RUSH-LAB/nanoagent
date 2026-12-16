from script_history import check as compare
from script_history import expected

EXPECTED = expected("009", "PRIYA")


def check(run):
    return compare(run, EXPECTED)
