"""Use case 002 of regex-quiz: six equivalence questions over a and b, 5 points each, exactly three of them equivalent pairs."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("equivalence", 5)] * 6, equivalent=3)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "002")
