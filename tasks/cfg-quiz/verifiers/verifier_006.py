"""Use case 006 of cfg-quiz: four write problems over a and b, each answer grammar at most two variables and five productions."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("write", 15)] * 4, max_variables=2, max_productions=5)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "006")
