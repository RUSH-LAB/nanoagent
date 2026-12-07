"""Use case 001 of pharma-distributor-flight-booking: the cheapest fare that lands within 90 minutes after the window, not the cheaper one 11 minutes later."""

from booking import check_answer, right_answers

# The trip as the prompt states it: booking date, arrival date, window (local at the destination), SVP approval held.
RIGHT = right_answers("001", '2026-11-20', '2026-12-04', '13:00', '17:00', svp_approval=False)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
