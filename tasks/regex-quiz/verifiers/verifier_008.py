"""Use case 008 of regex-quiz: three write problems and two equivalence questions over 0 and 1, 8 points each, no plus anywhere in the key."""

from quiz import check_run, expected, Request

REQUEST = Request(("0", "1"), [("write", 8)] * 3 + [("equivalence", 8)] * 2, no_plus=True)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "008")
