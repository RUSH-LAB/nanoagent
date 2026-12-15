"""Use case 003 of tm-quiz: compute problems for unary addition, binary increment and unary doubling, in order."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("compute", 10)] * 3, functions=["unary_add", "binary_increment", "unary_double"])
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "003")
