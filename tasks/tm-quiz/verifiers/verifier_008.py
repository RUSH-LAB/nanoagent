"""Use case 008 of tm-quiz: two decide problems, a compute problem, a trace and a classification, with uneven points."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("decide", 10), ("decide", 10), ("compute", 10), ("trace", 5), ("classify", 5)])
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "008")
