"""Use case 003 of stoich-yield: Fe2O3 + CO to Fe + CO2, yield of Fe."""

from stoich import answer, check_answer

# The reaction, masses and target the prompt states.
EXPECTED = answer(['Fe2O3', 'CO'], ['Fe', 'CO2'], {'Fe2O3': '250'}, 'Fe')


def check(run):
    return check_answer(run, EXPECTED)
