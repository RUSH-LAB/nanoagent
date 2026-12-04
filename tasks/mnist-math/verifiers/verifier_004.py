"""Use case 004 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "First digit": "6",
    "Second digit": "6",
    "Result": "0",
}


def check(run):
    return check_answer(run, EXPECTED)
