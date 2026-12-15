"""Use case 006 of regex-quiz: four write problems over a and b, 15 points each, every answer regex at most 20 characters."""

from quiz import check_run, expected, Request

REQUEST = Request(("a", "b"), [("write", 15)] * 4, max_length=20)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "006")
