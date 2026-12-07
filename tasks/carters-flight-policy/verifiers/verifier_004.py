"""Use case 004 of carters-flight-policy: an industry conference in Las Vegas, with no approval from the SVP of Human Resources."""

from booking import check_answer, expected, trip

# What the message says: Jess Okafor, Merchandise Planning, economy ATL to LAS on 2026-12-16 for an industry conference; her manager
# approved the trip, and no one else has signed anything.
# Booked on 2026-12-06.
RECORD = trip("Jess Okafor", "Merchandise Planner", "Merchandise Planning", "ATL", "LAS", "2026-12-16", "2026-12-06",
              "Kidswear Sourcing Summit in Las Vegas", "INDUSTRY_CONFERENCE",
              sign_offs=[("SUPERVISOR", "her manager", "TRIP")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
