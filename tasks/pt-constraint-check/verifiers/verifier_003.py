"""Use case 003 of pt-constraint-check: the verdict and every broken rule."""

from constraints import UNIVERSE, answer, check_answer

# The limits and allocation the prompt states.
HOLDINGS = [('NVDA', 'Tech', -0.1), ('AAPL', 'Tech', 0.35), ('UNH', 'Health', 0.3), ('CVX', 'Energy', 0.25)]
EXPECTED = answer(0.4, 0.7, 0.0, UNIVERSE, HOLDINGS, 0.15)


def check(run):
    return check_answer(run, EXPECTED)
