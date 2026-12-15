"""Use case 005 of regex-quiz: the key for last term's HW4, whose rubrics must catch every wrong regex in the Gradescope export."""

from quiz import FILES, check_run, expected, read_gradescope, Request

AB = ["a", "b"]
# HW4's languages, read from its prose, which code cannot parse.
HW4 = [
    # Contains bab.
    {"alphabet": AB, "match": "all", "conditions": [{"kind": "contains", "word": "bab"}]},
    # An even number of a's.
    {"alphabet": AB, "match": "all", "conditions": [{"kind": "count_mod", "symbol": "a", "modulus": 2, "remainder": 0}]},
    # Begins with a and ends with b.
    {"alphabet": AB, "match": "all", "conditions": [{"kind": "starts_with", "word": "a"}, {"kind": "ends_with", "word": "b"}]},
]
RESPONSES = read_gradescope(FILES / "005" / "hw4-responses.csv", ("a", "b"), ["Q1: Response", "Q2: Response", "Q3: Response"])
REQUEST = Request(("a", "b"), [("write", 10)] * 3, given=HW4, handout="hw4.tex", catch=RESPONSES)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "005")
