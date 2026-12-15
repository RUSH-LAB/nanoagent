"""Use case 005 of dfa-quiz: six easy problems over 0 and 1, 5 points each, smallest DFAs of at most 3 states, dead state counted."""

from quiz import Request, check_run, expected

REQUEST = Request(alphabet=("0", "1"), points=[5] * 6, states=(1, 3))
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "005")
