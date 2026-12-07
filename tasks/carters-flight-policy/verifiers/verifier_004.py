"""Use case 004 of carters-flight-policy: an industry conference in Las Vegas, with no approval from the SVP of Human Resources."""

from booking import check_answer, dated, expected, trip

# What the message says: Jess Okafor, Merchandise Planning, economy ATL to LAS 10 days after booking for an industry conference; her manager
# approved the trip, and no one else has signed anything.
# Booked on the run's date (rundate.today); every date counts from it.
RECORD = trip("Jess Okafor", "Merchandise Planner", "Merchandise Planning", "ATL", "LAS", dated("+10d"), dated("+0d"),
              "Kidswear Sourcing Summit in Las Vegas", "INDUSTRY_CONFERENCE",
              sign_offs=[("SUPERVISOR", "her manager", "TRIP")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
