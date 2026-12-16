"""Use case 002 of group-stage-standings: fifa tiebreakers."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Northgate Wanderers', "St Anne's Juniors", 'Parkside Albion', 'Harbour Lights']
EXPECTED = answer("002", TEAMS, "fifa")


def check(run):
    return check_answer(run, EXPECTED)
