"""Use case 001 of stoich-yield: C3H8 + O2 to CO2 + H2O, yield of CO2."""

from stoich import answer, check_answer

# The reaction, masses and target the prompt states.
EXPECTED = answer(['C3H8', 'O2'], ['CO2', 'H2O'], {'C3H8': '10.0', 'O2': '10.0'}, 'CO2')


def check(run):
    return check_answer(run, EXPECTED)
