"""Use case 001 of georgia-sao-flight-policy: a hearing date that may move, where every refundable fare is more than $150 over the same flights' plain fare."""

from booking import approval, check_answer, dated, expected, trip

# What the message says: Grace Holloway, GDOT, to an administrative hearing in Philadelphia 15 days after booking, whose
# date may still move; a refundable ticket, or the cheapest regular fare if refundable is not allowed; her
# supervisor, Marcus Bell, approved the trip 3 days before booking.
RECORD = trip("Grace Holloway", "Right-of-Way Specialist", "Georgia Department of Transportation", "ATL", "PHL",
              dated("+15d"), "Administrative hearing in Philadelphia", "HEARING", refundable_reason="DATE_NOT_FINAL",
              approvals=[approval("Marcus Bell", "Right-of-Way Manager", "IMMEDIATE_SUPERVISOR", "TRIP", dated("-3d"), "Approved.")])
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
