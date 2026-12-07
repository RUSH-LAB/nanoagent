"""Use case 002 of georgia-sao-flight-policy: business class to Honolulu with only the supervisor's trip approval on file."""

from booking import approval, check_answer, dated, expected, trip

# What the message says: Dr Kevin Park, Georgia DNR, to a coral reef management conference in Honolulu, flying
# 22 days after booking; asks for business because of the long flight; his supervisor, Linda Osei, approved the trip on
# 5 days before booking; nothing else is on file.
RECORD = trip("Kevin Park", "Marine Biologist", "Georgia Department of Natural Resources", "ATL", "HNL", dated("+22d"),
              "Coral reef management conference in Honolulu", "CONFERENCE", cabin="BUSINESS",
              approvals=[approval("Linda Osei", "Coastal Resources Director", "IMMEDIATE_SUPERVISOR", "TRIP", dated("-5d"), "Approved.")])
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, "002", RECORD)
