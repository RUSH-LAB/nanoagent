"""Use case 001 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "First digit": "5",
    "Second digit": "4",
    "Result": "20",
}


def check(run):
    return check_answer(run, EXPECTED)
