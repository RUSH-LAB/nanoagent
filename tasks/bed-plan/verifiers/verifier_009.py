from garden import check as compare
from garden import expected

EXPECTED = expected("009", ["potato", "beetroot", "garlic"])


def check(run):
    return compare(run, EXPECTED)
