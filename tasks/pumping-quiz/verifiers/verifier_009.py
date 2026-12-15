"""Use case 009 of pumping-quiz: three non-regularity problems over a and b, exactly three pitfalls each with deductions adding up to 12."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

REQUEST = Request(("a", "b"), [12] * 3, [NONREGULAR] * 3, pitfalls=3, pitfall_sum=True)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "009")
