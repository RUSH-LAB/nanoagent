"""Use case 004 of georgia-sao-flight-policy: Chicago with a $180 Delta credit from a cancelled trip."""

from booking import approval, check_answer, expected, trip

# What the message says: Terrence Hall, Georgia Department of Revenue, to a multistate tax meeting in Chicago on
# 22 December; he holds a $180 Delta credit from his cancelled October Nashville ticket, good through
# 31 March 2027; his supervisor, Dana Reyes, approved the trip on 2 December.
RECORD = trip("Terrence Hall", "Revenue Auditor", "Georgia Department of Revenue", "ATL", "ORD", "2026-12-22",
              "Multistate tax commission meeting in Chicago", "MEETING",
              airline_credits=[("Delta Air Lines", 18000, "2027-03-31", "Cancelled ATL-BNA ticket, October 2026")],
              approvals=[approval("Dana Reyes", "Audit Manager", "IMMEDIATE_SUPERVISOR", "TRIP", "2026-12-02", "Approved.")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
