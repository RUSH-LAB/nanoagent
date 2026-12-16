"""Use case 001 of CI Repair."""

from workflow import answer, check_answer

CASE = "001"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
