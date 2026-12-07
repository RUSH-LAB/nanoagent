"""Use case 002 of georgia-sao-flight-policy: business class to Honolulu with only the supervisor's trip approval on file."""

from booking import approval, check_answer, expected, trip

# What the message says: Dr Kevin Park, Georgia DNR, to a coral reef management conference in Honolulu, flying
# 28 December; asks for business because of the long flight; his supervisor, Linda Osei, approved the trip on
# 1 December; nothing else is on file.
RECORD = trip("Kevin Park", "Marine Biologist", "Georgia Department of Natural Resources", "ATL", "HNL", "2026-12-28",
              "Coral reef management conference in Honolulu", "CONFERENCE", cabin="BUSINESS",
              approvals=[approval("Linda Osei", "Coastal Resources Director", "IMMEDIATE_SUPERVISOR", "TRIP", "2026-12-01", "Approved.")])
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
