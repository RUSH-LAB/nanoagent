"""Use case 007 of marketing-flight-booking: a short inter-continental trip with a pre-trip class of service exception, so business."""

from booking import check_answer, expected, trip

TRIP = trip("MIA", "BOG", "+16d>work", "16:00", long_haul_region=True, wants_business=True, class_exception=True)
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
