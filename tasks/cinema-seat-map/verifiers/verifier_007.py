"""Use case 007 of cinema-seat-map: twelve rows with no row I: the row after H is J."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 3
EXPECTED = answer("007", "cinema.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
