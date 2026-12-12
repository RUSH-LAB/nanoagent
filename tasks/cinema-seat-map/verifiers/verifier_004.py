"""Use case 004 of cinema-seat-map: the most central pair in the best row takes a wheelchair space."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 2
EXPECTED = answer("004", "booking.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
