"""Use case 008 of dfa-quiz: four problems over a and b, 10 points each, two of them complements of each other."""

from quiz import Request, check_run, expected

REQUEST = Request(alphabet=("a", "b"), points=[10] * 4, complement_pair=True)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "008")
