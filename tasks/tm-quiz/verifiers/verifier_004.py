"""Use case 004 of tm-quiz: the key for the TA's own HW9, three decide problems, which stays unchanged."""

from quiz import check_run, expected, Request

AB = ["a", "b"]
# HW9's languages, read from its prose, which code cannot parse.
HW9 = [
    # The same number of a's and b's.
    {"alphabet": AB, "family": "counts", "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
    # b^n a^n.
    {"alphabet": AB, "family": "blocks", "blocks": ["b", "a"], "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
    # The even-length palindromes.
    {"alphabet": AB, "family": "palindromes", "even": True},
]
REQUEST = Request(("a", "b"), [("decide", 10), ("decide", 10), ("decide", 15)], given=HW9, handout="hw9.tex")
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "004")
