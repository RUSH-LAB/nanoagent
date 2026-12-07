"""Use case 004 of pharma-distributor-flight-booking: the lowest fare in the window is First class, and the red-eye landing at 01:05 is out."""

from booking import check_answer, right_answers

# The trip as the prompt states it: booking date, arrival date, window (local at the destination), SVP approval held.
RIGHT = right_answers("004", '2027-04-12', '2027-04-15', '08:00', '09:00', svp_approval=True)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
