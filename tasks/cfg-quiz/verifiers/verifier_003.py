"""Use case 003 of cfg-quiz: a Chomsky normal form problem for each of the three lecture grammars, in order."""

from quiz import FILES, check_run, expected, read_grammars, Request

LECTURE = read_grammars(FILES / "003" / "lecture-grammars.txt", ("a", "b"))
REQUEST = Request(("a", "b"), [("cnf", 10)] * 3, given_grammars=LECTURE)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "003")
