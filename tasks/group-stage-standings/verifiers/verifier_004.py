"""Use case 004 of group-stage-standings: fifa tiebreakers."""

from table import answer, check_answer

# The tiebreakers the prompt names, and the matchday it asks about.
EXPECTED = answer("004", "fifa")


def check(run):
    return check_answer(run, EXPECTED)
