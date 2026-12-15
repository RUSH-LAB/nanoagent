"""Use case 002 of tm-quiz: three decide problems over a, b and c covering equal blocks, powers of two and equal counts."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b", "c"), [("decide", 10)] * 3, families=("blocks", "powers", "counts"))
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "002")
