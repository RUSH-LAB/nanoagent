"""Use case 003 of energy-corporate-flight-booking: a single traveller with no visit yet, 25 days after the assignment started."""

from booking import check_answer, dated, expected, visit

TRIP = visit("Jordan Pike", "ATL", "MSP", dated("-7d"), dated("+177d"), "SINGLE", True, "", True,
             1088, dated("+18d"), dated("+21d"), dated("+0d"))
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
