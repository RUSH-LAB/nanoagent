from kitchen import check as compare
from kitchen import expected

EXPECTED = expected("006", ["sesame", "soya"])


def check(run):
    return compare(run, EXPECTED)
