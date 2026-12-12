"""Use case 005 of cinema-seat-map: five free seats in the best row have consecutive numbers but straddle an aisle."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 5
EXPECTED = answer("005", "seats_birthday.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
