"""Use case 001 of group-stage-standings: uefa tiebreakers."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Riverside Rovers', 'Hillcrest United', 'Old Mill Athletic', 'Canal Street FC']
EXPECTED = answer("001", TEAMS, "uefa")


def check(run):
    return check_answer(run, EXPECTED)
