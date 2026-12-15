"""Use case 010 of dfa-quiz: five problems over a and b, 40 points split evenly, each combining exactly two conditions, smallest DFAs of 4 to 7 states."""

from quiz import Request, check_run, expected

REQUEST = Request(alphabet=("a", "b"), points=[8] * 5, states=(4, 7), conditions=2)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "010")
