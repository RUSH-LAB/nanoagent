"""Use case 009 of dfa-quiz: three problems over 0 and 1, 10 points each, smallest DFAs of 3 or 4 states, each key with a fooling set."""

from quiz import Request, check_run, expected

REQUEST = Request(alphabet=("0", "1"), points=[10] * 3, states=(3, 4), fooling=True)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "009")
