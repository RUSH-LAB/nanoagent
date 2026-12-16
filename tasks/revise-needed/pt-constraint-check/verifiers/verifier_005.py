"""Use case 005 of pt-constraint-check: the verdict and every broken rule."""

from constraints import UNIVERSE, answer, check_answer, proposal

HOLDINGS, CASH = proposal("005")
# The limits the prompt states.
EXPECTED = answer(0.3, 0.45, 0.02, [*UNIVERSE, "COIN"], HOLDINGS, CASH)


def check(run):
    return check_answer(run, EXPECTED)
