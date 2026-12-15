"""Use case 003 of dfa-quiz: the key and rubric for the TA's own three problems in hw3.tex, which stays unchanged."""

from quiz import Request, check_run, expected

AB = ["a", "b"]
# The languages of hw3.tex's problems, read from its prose, which code cannot parse.
HW3 = [
    # Every a is immediately followed by a b.
    {"alphabet": AB, "match": "all", "conditions": [{"kind": "contains", "word": "aa", "negated": True}, {"kind": "ends_with", "word": "a", "negated": True}]},
    # Begins with an a and has an odd number of b's.
    {"alphabet": AB, "match": "all", "conditions": [{"kind": "starts_with", "word": "a"}, {"kind": "count_mod", "symbol": "b", "modulus": 2, "remainder": 1}]},
    # At least two a's, or ends in bb.
    {"alphabet": AB, "match": "any", "conditions": [{"kind": "at_least", "symbol": "a", "count": 2}, {"kind": "ends_with", "word": "bb"}]},
]
REQUEST = Request(alphabet=("a", "b"), points=[12, 10, 8], given=HW3, handout="hw3.tex")
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "003")
