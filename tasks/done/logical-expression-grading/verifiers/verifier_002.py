"""Use case 002 of logical-expression-grading: question 2, backup-power."""

from grading import check as check_answer
from grading import solve

# The question the message asks to grade.
QUESTION = 2
EXPECTED = solve("002", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
