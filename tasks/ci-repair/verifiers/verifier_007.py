"""Use case 007 of CI Repair."""

from workflow import answer, check_answer

CASE = "007"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
