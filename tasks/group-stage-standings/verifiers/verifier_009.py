"""Use case 009 of group-stage-standings: uefa tiebreakers: three teams level on points beat each other in a circle by the same score, so head to head cannot split them at all and the overall goal difference, then goals scored, rank them."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Silver Foxes', 'Old Boys United', 'Grey Wanderers', 'Slow Motion FC']
EXPECTED = answer("009", TEAMS, "uefa")


def check(run):
    return check_answer(run, EXPECTED)
