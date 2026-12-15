"""Use case 006 of group-stage-standings: a double round robin under uefa tiebreakers: the top two are level on points, each won one of their two meetings, and the head-to-head goal difference over both decides against the overall goal difference."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Ashby Villa', 'Brackley Dynamo', 'Cotswold Rangers', 'Dunmore Athletic']
EXPECTED = answer("006", TEAMS, "uefa")


def check(run):
    return check_answer(run, EXPECTED)
