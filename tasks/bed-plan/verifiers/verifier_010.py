from garden import check as compare
from garden import expected

EXPECTED = expected("010", ["courgette", "carrot", "broad bean", "cabbage"])


def check(run):
    return compare(run, EXPECTED)
