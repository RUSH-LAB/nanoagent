"""Use case 003 of logical-expression-grading: question 3, relay-warning."""

from grading import check as check_answer
from grading import solve

# The question the message asks to grade.
QUESTION = 3
EXPECTED = solve("003", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
