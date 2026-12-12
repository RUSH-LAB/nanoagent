"""Use case 007 of tamucc-flight-policy: a federal grant to Panama with no Open Skies exception: lower cost and convenience excuse no foreign airline, so the cheapest U.S.-flag fare is booked, a United code-share on Copa's nonstop."""

from booking import check_answer, expected, trip

TRIP = trip("Houston", "Panama City", "+40d>work-1d", funding="federal", foreign=True, approvals=("concur", "foreign"))
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
