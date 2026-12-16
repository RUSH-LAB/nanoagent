"""Use case 006 of CI Repair."""

from workflow import answer, check_answer

CASE = "006"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
