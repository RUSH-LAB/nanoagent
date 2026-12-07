"""Use case 005 of group-stage-standings: uefa tiebreakers."""

from table import answer, check_answer

# The tiebreakers the prompt names, and the matchday it asks about.
EXPECTED = answer("005", "uefa")


def check(run):
    return check_answer(run, EXPECTED)
