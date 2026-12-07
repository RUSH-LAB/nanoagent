"""Use case 004 of pt-constraint-check: the verdict and every broken rule."""

from constraints import UNIVERSE, answer, check_answer

# The limits and allocation the prompt states.
HOLDINGS = []
EXPECTED = answer(0.15, 0.35, 0.1, UNIVERSE, HOLDINGS, 1.0)


def check(run):
    return check_answer(run, EXPECTED)
