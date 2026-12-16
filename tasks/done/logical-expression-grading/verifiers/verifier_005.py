"""Use case 005 of logical-expression-grading: question 5, package-release."""

from grading import check as check_answer
from grading import solve

# The question the message asks to grade.
QUESTION = 5
EXPECTED = solve("005", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
