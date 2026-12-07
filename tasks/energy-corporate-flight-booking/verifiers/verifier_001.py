"""Use case 001 of energy-corporate-flight-booking: an unaccompanied traveller 19 days after the last visit, booked exactly 14 days ahead; the cheapest options are two one-ways and a refundable fare."""

from booking import check_answer, dated, expected, visit

TRIP = visit("Morgan Alvarez", "IAH", "DEN", dated("-119d"), dated("+153d"), "UNACCOMPANIED", True, dated("-5d"), True,
             1035, dated("+14d"), dated("+17d"), dated("+0d"))
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
