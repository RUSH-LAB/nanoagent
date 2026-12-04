"""Use case 005 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "First digit": "3",
    "Second digit": "7",
    "Result": "10",
}


def check(run):
    return check_answer(run, EXPECTED)
