"""Use case 006 of dfa-quiz: one hard problem over a and b, 20 points, smallest DFA of 6 or more states, with a fooling set proving the key minimal."""

from quiz import Request, check_run, expected

REQUEST = Request(alphabet=("a", "b"), points=[20], states=(6, 10**6), fooling=True)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "006")
