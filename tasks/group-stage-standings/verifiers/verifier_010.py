"""Use case 010 of group-stage-standings: fifa tiebreakers with a postponed match never replayed: the two teams it involved are level on every count, fair play included, so the seed decides."""

from table import answer, check_answer

# The teams the prompt names, best seed first, the tiebreakers it names, and the matchday it asks about.
TEAMS = ['Thornfield', 'Mossley Vale', 'Ainsdale', 'Greenbank']
EXPECTED = answer("010", TEAMS, "fifa")


def check(run):
    return check_answer(run, EXPECTED)
