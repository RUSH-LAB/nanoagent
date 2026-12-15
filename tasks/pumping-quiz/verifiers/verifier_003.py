"""Use case 003 of pumping-quiz: the key for the TA's own HW5, four non-regular languages, which stays unchanged."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

AB = ["a", "b"]
# HW5's languages, read from its prose, which code cannot parse.
HW5 = [
    # More a's than b's.
    {"alphabet": AB, "family": "counts", "conditions": [{"coefficients": [1, -1], "relation": ">", "constant": 0}]},
    # a^n b^(n+1).
    {"alphabet": AB, "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": -1}]},
    # w w^R, the even-length palindromes.
    {"alphabet": AB, "family": "palindromes", "even": True},
    # a^n b^n a^n.
    {
        "alphabet": AB,
        "family": "blocks",
        "blocks": ["a", "b", "a"],
        "conditions": [{"coefficients": [1, -1, 0], "relation": "=", "constant": 0}, {"coefficients": [0, 1, -1], "relation": "=", "constant": 0}],
    },
]
REQUEST = Request(("a", "b"), [10, 10, 15, 15], [NONREGULAR] * 4, given=HW5, handout="hw5.tex")
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "003")
