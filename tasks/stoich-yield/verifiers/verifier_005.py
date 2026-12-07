"""Use case 005 of stoich-yield: Cu + AgNO3 to Cu(NO3)2 + Ag, yield of Ag."""

from stoich import answer, check_answer

# The reaction, masses and target the prompt states.
EXPECTED = answer(['Cu', 'AgNO3'], ['Cu(NO3)2', 'Ag'], {'Cu': '3.1773', 'AgNO3': '16.9874'}, 'Ag')


def check(run):
    return check_answer(run, EXPECTED)
