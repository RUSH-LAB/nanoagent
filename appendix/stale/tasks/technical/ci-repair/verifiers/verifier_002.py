"""Use case 002 of CI Repair."""

from workflow import answer, check_answer

CASE = "002"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
