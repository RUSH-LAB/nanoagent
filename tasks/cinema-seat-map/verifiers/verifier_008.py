"""Use case 008 of cinema-seat-map: one person: every free seat in the best row would strand another, so the rows either side, the one further back."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 1
EXPECTED = answer("008", "seats.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
