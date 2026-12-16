from garden import check as compare
from garden import expected

EXPECTED = expected("007", ["french bean", "onion"])


def check(run):
    return compare(run, EXPECTED)
