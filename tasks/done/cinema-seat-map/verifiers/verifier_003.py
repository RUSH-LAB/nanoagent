"""Use case 003 of cinema-seat-map: the most central three in the best row would strand a lone seat."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 3
EXPECTED = answer("003", "screenshot.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
