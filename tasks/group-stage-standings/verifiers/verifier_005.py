"""Use case 005 of group-stage-standings: uefa tiebreakers."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Lakeside Lions', 'Moor Lane', 'Bridgefield', 'Quarry Bank']
EXPECTED = answer("005", TEAMS, "uefa")


def check(run):
    return check_answer(run, EXPECTED)
