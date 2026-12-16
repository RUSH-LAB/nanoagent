"""Use case 001 of cinema-seat-map: a couple in the best row, the most central pair."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 2
EXPECTED = answer("001", "seats.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
