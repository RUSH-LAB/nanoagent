"""Use case 008 of tamucc-flight-policy: a state-funded trip to Washington, D.C. about federal funding: OSFR and the President's office were informed, which is all the guidebook asks (no approval), so the STMP contract airline's cheapest economy fare with seats is booked."""

from booking import check_answer, expected, trip

TRIP = trip("Corpus Christi", "Washington", "+24d>work-1d", dc_funding=True, dc_notice=True)
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
