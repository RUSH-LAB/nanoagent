"""Use case 002 of cfg-quiz: four ambiguity problems over a and b, 10 points each."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("ambiguous", 10)] * 4)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "002")
