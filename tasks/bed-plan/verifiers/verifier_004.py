from garden import check as compare
from garden import expected

EXPECTED = expected("004", ["leek", "pea", "parsnip"])


def check(run):
    return compare(run, EXPECTED)
