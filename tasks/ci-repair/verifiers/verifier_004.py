"""Use case 004 of CI Repair."""

from workflow import answer, check_answer

CASE = "004"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
