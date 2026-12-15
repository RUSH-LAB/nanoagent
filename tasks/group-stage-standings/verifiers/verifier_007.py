"""Use case 007 of group-stage-standings: fifa tiebreakers: second place is between two teams level on points, and the overall goal difference ranks one above the team that beat it."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Accounts', 'Loading Bay', 'IT Support', 'Night Shift']
EXPECTED = answer("007", TEAMS, "fifa")


def check(run):
    return check_answer(run, EXPECTED)
