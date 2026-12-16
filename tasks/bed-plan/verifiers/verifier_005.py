from garden import check as compare
from garden import expected

EXPECTED = expected("005", ["tomato", "squash"])


def check(run):
    return compare(run, EXPECTED)
