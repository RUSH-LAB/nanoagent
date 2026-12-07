"""Use case 002 of pharma-distributor-flight-booking: exactly 7 days ahead needs no SVP approval, and the lowest fare wins over the refundable one."""

from booking import check_answer, dated, right_answers

# The trip as the prompt states it: booking date (the run's date), arrival date, window (local at the destination), SVP approval held.
RIGHT = right_answers("002", dated("+0d"), dated("+7d"), '09:00', '11:00', svp_approval=False)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
