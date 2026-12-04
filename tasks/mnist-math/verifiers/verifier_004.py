"""Use case 004 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "Number 1": "31900044",
    "Number 2": "754",
    "Result": "42307 remainder 566",
}


def check(run):
    return check_answer(run, EXPECTED)
