"""Use case 001 of georgia-sao-flight-policy: a hearing date that may move, where every refundable fare is more than $150 over the same flights' plain fare."""

from booking import approval, check_answer, expected, trip

# What the message says: Grace Holloway, GDOT, to an administrative hearing in Philadelphia on 21 December whose
# date may still move; a refundable ticket, or the cheapest regular fare if refundable is not allowed; her
# supervisor, Marcus Bell, approved the trip on 3 December.
RECORD = trip("Grace Holloway", "Right-of-Way Specialist", "Georgia Department of Transportation", "ATL", "PHL",
              "2026-12-21", "Administrative hearing in Philadelphia", "HEARING", refundable_reason="DATE_NOT_FINAL",
              approvals=[approval("Marcus Bell", "Right-of-Way Manager", "IMMEDIATE_SUPERVISOR", "TRIP", "2026-12-03", "Approved.")])
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
