"""Use case 004 of pharma-distributor-flight-booking: the lowest fare in the window is First class, and the red-eye landing at 01:05 is out."""

from booking import check_answer, dated, right_answers

# The trip as the prompt states it: booking date (the run's date), arrival date, window (local at the destination), SVP approval held.
RIGHT = right_answers("004", dated("+0d"), dated("+3d"), '08:00', '09:00', svp_approval=True)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
