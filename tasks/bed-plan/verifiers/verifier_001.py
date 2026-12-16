from garden import check as compare
from garden import expected

EXPECTED = expected("001", ["carrot", "potato", "kale"])


def check(run):
    return compare(run, EXPECTED)
