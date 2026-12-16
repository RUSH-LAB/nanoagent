from garden import check as compare
from garden import expected

EXPECTED = expected("003", ["cabbage", "courgette"])


def check(run):
    return compare(run, EXPECTED)
