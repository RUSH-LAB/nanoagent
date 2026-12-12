"""Use case 006 of cinema-seat-map: nearly sold out: no six together anywhere."""

from seats import answer, check_answer

# How many are going, as the message says.
PARTY = 6
EXPECTED = answer("006", "seatmap.png", PARTY)


def check(run):
    return check_answer(run, EXPECTED)
