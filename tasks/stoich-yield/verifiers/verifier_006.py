"""Use case 006 of stoich-yield: KMnO4 + HCl to KCl + MnCl2 + Cl2 + H2O, yield of Cl2: six species, and the reactant with far more moles is the limiting one."""

from stoich import answer, check_answer

# The reaction, masses and target the prompt states.
EXPECTED = answer(['KMnO4', 'HCl'], ['KCl', 'MnCl2', 'Cl2', 'H2O'], {'KMnO4': '15.8', 'HCl': '25.0'}, 'Cl2')


def check(run):
    return check_answer(run, EXPECTED)
