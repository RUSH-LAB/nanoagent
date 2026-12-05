"""Use case 004 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images.
DIGITS = [
    "31900044", "754",
]
EXPECTED = solve("divide", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
