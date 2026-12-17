"""Use case 010 of cinema-seat-map: the most central four would strand a seat, and the next two are equally central: the one further left."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 4
EXPECTED = answer("010", "seat_plan.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
