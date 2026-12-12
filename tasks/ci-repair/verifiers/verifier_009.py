"""Use case 009 of CI Repair."""

from workflow import answer, check_answer

CASE = "009"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
