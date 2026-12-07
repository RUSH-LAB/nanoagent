"""Use case 005 of georgia-sao-flight-policy: a nonstop wanted to Denver; the connection saves $210 and adds exactly two hours."""

from booking import approval, check_answer, dated, expected, trip

# What the message says: Sofia Ramirez, Georgia Forestry Commission, to a wildfire training in Denver, flying
# 23 days after booking; she would like a nonstop; her supervisor, Paul Whitaker, approved the trip 2 days before booking.
RECORD = trip("Sofia Ramirez", "Fire Management Officer", "Georgia Forestry Commission", "ATL", "DEN", dated("+23d"),
              "Wildfire incident command training in Denver", "TRAINING", prefers_nonstop=True,
              approvals=[approval("Paul Whitaker", "Chief Ranger", "IMMEDIATE_SUPERVISOR", "TRIP", dated("-2d"), "Approved.")])
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
