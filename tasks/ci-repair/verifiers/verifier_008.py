"""Use case 008 of CI Repair."""

from workflow import answer, check_answer

CASE = "008"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
