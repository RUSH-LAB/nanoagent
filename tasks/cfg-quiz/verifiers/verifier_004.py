"""Use case 004 of cfg-quiz: the key for the TA's own HW6, four write problems, which stays unchanged."""

from quiz import check_run, expected, Request

AB = ["a", "b"]
# HW6's languages, read from its prose, which code cannot parse.
HW6 = [
    # a^n b^(2n).
    {"alphabet": AB, "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [2, -1], "relation": "=", "constant": 0}]},
    # a^n b^m with n <= m.
    {"alphabet": AB, "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [1, -1], "relation": "<=", "constant": 0}]},
    # The even-length palindromes.
    {"alphabet": AB, "family": "palindromes", "even": True},
    # The same number of a's and b's.
    {"alphabet": AB, "family": "counts", "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
]
REQUEST = Request(("a", "b"), [("write", 5), ("write", 5), ("write", 10), ("write", 10)], given=HW6, handout="hw6.tex")
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "004")
