"""Use case 009 of tm-quiz: the key for the TA's own six-language decidability worksheet, which stays unchanged."""

from quiz import check_run, expected, Request

# The worksheet's properties, read from its LaTeX, which code cannot parse.
WORKSHEET = [
    {"name": "states_even"},
    {"name": "halts_within", "input": "", "steps": 1000},
    {"name": "accepts", "input": "101"},
    {"name": "language_finite"},
    {"name": "rejects", "input": "0"},
    {"name": "accepts_at_most", "k": 1},
]
REQUEST = Request(("0", "1"), [("classify", 5)] * 6, properties=WORKSHEET, handout="computability-worksheet.tex")
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "009")
