from garden import check as compare
from garden import expected

EXPECTED = expected("002", ["onion", "broad bean", "lettuce"])


def check(run):
    return compare(run, EXPECTED)
