"""Use case 001 of dfa-quiz: five medium problems over a and b, 10 points each, smallest DFAs of 3 to 5 states."""

from quiz import Request, check_run, expected

REQUEST = Request(alphabet=("a", "b"), points=[10] * 5, states=(3, 5))
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "001")
