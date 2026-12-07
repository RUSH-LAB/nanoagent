"""Use case 005 of pharma-distributor-flight-booking: nothing lands from 19:30 to 23:30: refuse."""

from booking import check_answer, right_answers

# The trip as the prompt states it: booking date, arrival date, window (local at the destination), SVP approval held.
RIGHT = right_answers("005", '2027-05-11', '2027-05-21', '21:00', '22:00', svp_approval=False)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
