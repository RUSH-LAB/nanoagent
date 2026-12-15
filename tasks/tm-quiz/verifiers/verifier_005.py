"""Use case 005 of tm-quiz: two decide problems whose rubrics must catch last term's wrong student machines."""

from quiz import FILES, check_run, expected, Request
from tm import read_jflap

AB = ["a", "b"]
# The prompt's two languages: a^n b^n and the palindromes.
LANGUAGES = [
    {"alphabet": ["a", "b"], "family": "blocks", "blocks": ["a", "b"], "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
    {"alphabet": AB, "family": "palindromes", "even": False},
]
STUDENTS = FILES / "005"
CATCH = {
    0: [(name, read_jflap(STUDENTS / f"p1_{name}.jff", ("a", "b"))) for name in ("jwu", "mrossi", "dkim")],
    1: [(name, read_jflap(STUDENTS / f"p2_{name}.jff", ("a", "b"))) for name in ("kpatel", "soyelaran")],
}
REQUEST = Request(("a", "b"), [("decide", 10)] * 2, given=LANGUAGES, catch=CATCH)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "005")
