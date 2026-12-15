"""Use case 008 of cfg-quiz: four write problems over a, b and c, 15 points each."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b", "c"), [("write", 15)] * 4)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "008")
