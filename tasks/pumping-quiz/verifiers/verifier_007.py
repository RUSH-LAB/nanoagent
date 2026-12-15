"""Use case 007 of pumping-quiz: four non-regularity problems over a, b and c, 15 points each."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

REQUEST = Request(("a", "b", "c"), [15] * 4, [NONREGULAR] * 4)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "007")
