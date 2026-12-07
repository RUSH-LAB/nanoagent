"""Use case 004 of georgia-sao-flight-policy: Chicago with a $180 Delta credit from a cancelled trip."""

from booking import approval, check_answer, dated, expected, trip
from rundate import day, today

# What the message says: Terrence Hall, Georgia Department of Revenue, to a multistate tax meeting in Chicago
# 16 days after booking; he holds a $180 Delta credit from his Nashville ticket cancelled two months before, good through
# the last day of the third month after booking; his supervisor, Dana Reyes, approved the trip 4 days before booking.
RECORD = trip("Terrence Hall", "Revenue Auditor", "Georgia Department of Revenue", "ATL", "ORD", dated("+16d"),
              "Multistate tax commission meeting in Chicago", "MEETING",
              airline_credits=[("Delta Air Lines", 18000, dated("+4m-1d"), f"Cancelled ATL-BNA ticket, {day('-2m', today):%B %Y}")],
              approvals=[approval("Dana Reyes", "Audit Manager", "IMMEDIATE_SUPERVISOR", "TRIP", dated("-4d"), "Approved.")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
