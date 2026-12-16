"""Use case 004 of stoich-yield: Ca3(PO4)2 + H2SO4 to CaSO4 + H3PO4, yield of H3PO4."""

from stoich import answer, check_answer

# The reaction, masses and target the prompt states.
EXPECTED = answer(['Ca3(PO4)2', 'H2SO4'], ['CaSO4', 'H3PO4'], {'Ca3(PO4)2': '100', 'H2SO4': '100'}, 'H3PO4')


def check(run):
    return check_answer(run, EXPECTED)
