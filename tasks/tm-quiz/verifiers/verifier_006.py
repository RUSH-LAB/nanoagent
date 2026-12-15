"""Use case 006 of tm-quiz: six classify problems over a and b, two of each answer, at least three using Rice's theorem."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("classify", 5)] * 6, answers={"decidable": 2, "semi-decidable": 2, "neither": 2}, rice_at_least=3)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "006")
