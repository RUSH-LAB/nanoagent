"""Use case 003 of group-stage-standings: fifa tiebreakers, after matchday 2."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Elm Park', 'Railway Inn XI', 'Foundry Lane', 'The Gasworks']
EXPECTED = answer("003", TEAMS, "fifa", 2)


def check(run):
    return check_answer(run, EXPECTED)
