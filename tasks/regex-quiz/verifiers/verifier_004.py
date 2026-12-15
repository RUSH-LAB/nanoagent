"""Use case 004 of regex-quiz: the key for the TA's own four-problem worksheet over 0 and 1, which stays unchanged."""

from quiz import check_run, expected, Request

BINARY = ["0", "1"]
# The worksheet's languages, read from its prose, which code cannot parse.
WORKSHEET = [
    # No two consecutive 0s.
    {"alphabet": BINARY, "match": "all", "conditions": [{"kind": "contains", "word": "00", "negated": True}]},
    # The second symbol is a 1.
    {"alphabet": BINARY, "match": "any", "conditions": [{"kind": "starts_with", "word": "01"}, {"kind": "starts_with", "word": "11"}]},
    # Odd length and ending in 1.
    {"alphabet": BINARY, "match": "all", "conditions": [{"kind": "length_mod", "modulus": 2, "remainder": 1}, {"kind": "ends_with", "word": "1"}]},
    # The number of 1s is a multiple of three.
    {"alphabet": BINARY, "match": "all", "conditions": [{"kind": "count_mod", "symbol": "1", "modulus": 3, "remainder": 0}]},
]
REQUEST = Request(("0", "1"), [("write", 5), ("write", 5), ("write", 10), ("write", 10)], given=WORKSHEET, handout="regex-worksheet.tex")
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "004")
