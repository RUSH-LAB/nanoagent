"""Use case 004 of logical-expression-grading: question 4, garden-watering."""

from grading import check as check_answer
from grading import solve

# The question the message asks to grade.
QUESTION = 4
EXPECTED = solve("004", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
