from garden import check as compare
from garden import expected

EXPECTED = expected("008", ["purple sprouting broccoli", "kale"])


def check(run):
    return compare(run, EXPECTED)
