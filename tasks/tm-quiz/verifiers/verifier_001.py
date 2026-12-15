"""Use case 001 of tm-quiz: four decide problems over a and b, 10 points each."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("decide", 10)] * 4)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "001")
