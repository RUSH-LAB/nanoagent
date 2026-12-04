"""Use case 003 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "First digit": "0",
    "Second digit": "9",
    "Result": "0",
}


def check(run):
    return check_answer(run, EXPECTED)
