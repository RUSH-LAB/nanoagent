"""Use case 003 of group-stage-standings: fifa tiebreakers, after matchday 2."""

from table import answer, check_answer

# The tiebreakers the prompt names, and the matchday it asks about.
EXPECTED = answer("003", "fifa", 2)


def check(run):
    return check_answer(run, EXPECTED)
