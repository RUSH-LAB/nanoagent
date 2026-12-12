"""Use case 009 of cinema-seat-map: two blocks equally central in the best row: the one further left."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 2
EXPECTED = answer("009", "map.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
