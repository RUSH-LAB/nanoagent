"""Use case 002 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "First digit": "1",
    "Second digit": "9",
    "Result": "-8",
}


def check(run):
    return check_answer(run, EXPECTED)
