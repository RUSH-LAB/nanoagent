"""Use case 001 of pumping-quiz: four non-regularity problems over a and b, 10 points each, at least two pitfalls each."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

REQUEST = Request(("a", "b"), [10] * 4, [NONREGULAR] * 4)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "001")
