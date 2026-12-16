"""Use case 002 of cinema-seat-map: no four together in the best row, and the rows either side equally near it: the one further back."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 4
EXPECTED = answer("002", "IMG_4471.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
