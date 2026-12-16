"""Use case 010 of alaska-aam60-flight-policy: travel within Alaska on the commissioner approved travel plan meets the pre-trip approval requirement, and the agency decided the ticket must be refundable: the cheapest refundable economy fare with seats."""

from booking import check_answer, expected, trip

TRIP = trip("FAI", "JNU", "+27d>tue>work", arrive_by="13:30", in_state=True, travel_plan=True, approvals=(), refundable_needed=True)
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
