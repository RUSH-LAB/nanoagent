"""Use case 003 of regex-quiz: a convert problem for each of the three lecture DFAs, in order, 10 points each."""

from quiz import FILES, check_run, expected, read_jflap, Request

LECTURE = [read_jflap(FILES / "003" / f"lecture7-ex{number}.jff", ("a", "b")) for number in (1, 2, 3)]
REQUEST = Request(("a", "b"), [("convert", 10)] * 3, given_dfas=LECTURE)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "003")
