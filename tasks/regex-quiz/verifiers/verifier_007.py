"""Use case 007 of regex-quiz: two write problems, two equivalence questions and one convert problem over a and b, with uneven points."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("write", 10), ("write", 10), ("equivalence", 5), ("equivalence", 5), ("convert", 20)])
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "007")
