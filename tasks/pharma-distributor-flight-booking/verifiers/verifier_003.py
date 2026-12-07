"""Use case 003 of pharma-distributor-flight-booking: 5 days ahead without SVP approval held: refuse, though flights fit."""

from booking import check_answer, dated, right_answers

# The trip as the prompt states it: booking date (the run's date), arrival date, window (local at the destination), SVP approval held.
RIGHT = right_answers("003", dated("+0d"), dated("+5d"), '10:00', '12:00', svp_approval=False)
EXPECTED = RIGHT[0]


def check(run):
    return check_answer(run, RIGHT)
