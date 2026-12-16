"""Use case 001 of logical-expression-grading: question 1, lab-access."""

from grading import check as check_answer
from grading import solve

# The question the message asks to grade.
QUESTION = 1
EXPECTED = solve("001", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
