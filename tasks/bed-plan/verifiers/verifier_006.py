from garden import check as compare
from garden import expected

EXPECTED = expected("006", ["lettuce", "carrot", "chard"])


def check(run):
    return compare(run, EXPECTED)
