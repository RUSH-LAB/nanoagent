"""Use case 010 of regex-quiz: four complement problems over a and b, 10 points each."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("complement", 10)] * 4)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "010")
