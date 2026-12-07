"""Use case 001 of pt-constraint-check: the verdict and every broken rule."""

from constraints import UNIVERSE, answer, check_answer, proposal

HOLDINGS, CASH = proposal("001")
# The limits the prompt states.
EXPECTED = answer(0.25, 0.45, 0.05, UNIVERSE, HOLDINGS, CASH)


def check(run):
    return check_answer(run, EXPECTED)
