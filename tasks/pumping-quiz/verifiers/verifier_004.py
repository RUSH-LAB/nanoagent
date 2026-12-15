"""Use case 004 of pumping-quiz: the key for the TA's regular-or-not worksheet, three of its five languages secretly regular."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

AB = ["a", "b"]
# The worksheet's languages, read from its LaTeX, which code cannot parse.
WORKSHEET = [
    # a^n b^n.
    {"alphabet": AB, "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
    # #a and #b leave the same remainder divided by 3.
    {"alphabet": AB, "family": "counts", "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0, "modulus": 3}]},
    # a^n b^m with n <= m <= 2n.
    {
        "alphabet": AB,
        "family": "blocks",
        "blocks": ["a", "b"],
        "conditions": [{"coefficients": [1, -1], "relation": "<=", "constant": 0}, {"coefficients": [2, -1], "relation": ">=", "constant": 0}],
    },
    # a^n b^m with n + m even.
    {"alphabet": AB, "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [1, 1], "relation": "=", "constant": 0, "modulus": 2}]},
    # a^n b^n with n at most 3.
    {
        "alphabet": AB,
        "family": "blocks",
        "blocks": ["a", "b"],
        "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}, {"coefficients": [1, 0], "relation": "<=", "constant": 3}],
    },
]
REQUEST = Request(("a", "b"), [6] * 5, [NONREGULAR, REGULAR, NONREGULAR, REGULAR, REGULAR], given=WORKSHEET, handout="regular-or-not.tex")
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "004")
