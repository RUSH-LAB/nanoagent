"""Use case 004 of group-stage-standings: fifa tiebreakers."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Westbrook Town', 'Kingsley Park', 'Abbey Road Rangers', 'Fenwick Colts']
EXPECTED = answer("004", TEAMS, "fifa")


def check(run):
    return check_answer(run, EXPECTED)
