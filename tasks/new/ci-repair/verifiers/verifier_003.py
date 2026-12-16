"""Use case 003 of CI Repair."""

from workflow import answer, check_answer

CASE = "003"
EXPECTED = answer(CASE)


def check(run):
    return check_answer(run, CASE)
