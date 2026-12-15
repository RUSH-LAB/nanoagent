"""Use case 008 of stoich-yield: CoCl2·6H2O + Na2CO3 to CoCO3 + NaCl + H2O, yield of CoCO3: cobalt beside carbonate, and a hydrate whose water counts in its molar mass and in the products."""

from stoich import answer, check_answer

# The reaction, masses and target the prompt states.
EXPECTED = answer(['CoCl2·6H2O', 'Na2CO3'], ['CoCO3', 'NaCl', 'H2O'], {'CoCl2·6H2O': '23.8', 'Na2CO3': '10.0'}, 'CoCO3')


def check(run):
    return check_answer(run, EXPECTED)
