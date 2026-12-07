"""Use case 004 of fsd-africa-flight-policy: a flexible fare to Cairo for a workshop that may move, approved by the DCS but not yet by the CFO."""

from booking import check_answer, expected, trip

# What the message says: Brian Mutua, investment analyst, JG4, to a capital markets workshop in Cairo at 09:00
# on 21 January, whose dates the hosts may still move; asks for a refundable economy ticket; the DCS, Grace
# Njeri, has approved the flexible fare; the CFO has not answered yet.
RECORD = trip("Brian Mutua", "Investment Analyst", "NBO", "CAI", "2027-01-20", "2027-01-21 09:00",
              "Capital markets workshop in Cairo", "CONFERENCE", job_grade=4, wants_flexible_fare=True,
              dates_may_move=True, sign_offs=[("DIRECTOR_CORPORATE_SERVICES", "Grace Njeri", "FLEXIBLE_FARE")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
