"""Use case 007 of blackbaud-flight-policy: a vacation flight added to a business trip is personal air travel, which may not be booked in Concur nor paid on the corporate card, even if the traveller repays it."""

from booking import check_answer, expected, trip

TRIP = trip("SAN", "OGG", "+27d>sat", personal=True)
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
