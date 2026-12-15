"""Use case 007 of cfg-quiz: two write problems, a derivation, an ambiguity problem and a conversion, with uneven points."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("write", 10), ("write", 10), ("derive", 5), ("ambiguous", 5), ("cnf", 20)])
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "007")
