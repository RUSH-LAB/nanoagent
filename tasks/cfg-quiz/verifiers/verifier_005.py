"""Use case 005 of cfg-quiz: the key for last spring's HW7, whose rubrics must catch every wrong grammar in the Gradescope export."""

from quiz import FILES, check_run, expected, read_gradescope, Request

AB = ["a", "b"]
# HW7's languages, read from its prose, which code cannot parse.
HW7 = [
    # a^n b^n.
    {"alphabet": AB, "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
    # All palindromes.
    {"alphabet": AB, "family": "palindromes", "even": False},
    # As many a's as b's.
    {"alphabet": AB, "family": "counts", "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
]
RESPONSES = read_gradescope(FILES / "005" / "hw7-responses.csv", ("a", "b"), ["Q1: Response", "Q2: Response", "Q3: Response"])
REQUEST = Request(("a", "b"), [("write", 10)] * 3, given=HW7, handout="hw7.tex", catch=RESPONSES)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "005")
