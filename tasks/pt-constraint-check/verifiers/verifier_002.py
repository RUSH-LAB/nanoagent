"""Use case 002 of pt-constraint-check: the verdict and every broken rule."""

from constraints import UNIVERSE, answer, check_answer

# The limits and allocation the prompt states.
HOLDINGS = [('NVTX', 'Tech', 0.1), ('ORBL', 'Tech', 0.2), ('QNTM', 'Tech', 0.15), ('HLXA', 'Health', 0.3), ('PWRG', 'Energy', 0.15)]
EXPECTED = answer(0.3, 0.45, 0.1, UNIVERSE, HOLDINGS, 0.1)


def check(run):
    return check_answer(run, EXPECTED)
