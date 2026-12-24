"""Use case 002 of stoich-yield: CuSO4·5H2O to CuSO4 + H2O, yield of CuSO4."""

from stoich import answer, check_answer

# The reaction, masses and target the prompt states.
EXPECTED = answer(['CuSO4·5H2O'], ['CuSO4', 'H2O'], {'CuSO4·5H2O': '12.5'}, 'CuSO4')


def check(run):
    return check_answer(run, EXPECTED)
