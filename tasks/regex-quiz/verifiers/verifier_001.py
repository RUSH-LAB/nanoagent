"""Use case 001 of regex-quiz: five write problems over a and b, 10 points each."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("write", 10)] * 5)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "001")
