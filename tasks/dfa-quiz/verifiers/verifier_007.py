"""Use case 007 of dfa-quiz: four problems over a, b and c, 15 points each, using only substring and count-mod conditions."""

from quiz import Request, check_run, expected

REQUEST = Request(alphabet=("a", "b", "c"), points=[15] * 4, kinds=("contains", "count_mod"))
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "007")
