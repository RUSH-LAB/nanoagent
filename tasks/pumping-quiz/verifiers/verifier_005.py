"""Use case 005 of pumping-quiz: five problems over a and b, 10 points each, exactly one of them secretly regular."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"

REQUEST = Request(("a", "b"), [10] * 5, [None] * 5, regular_count=1)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "005")
