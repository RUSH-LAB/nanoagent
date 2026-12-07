"""Use case 005 of georgia-sao-flight-policy: a nonstop wanted to Denver; the connection saves $210 and adds exactly two hours."""

from booking import approval, check_answer, expected, trip

# What the message says: Sofia Ramirez, Georgia Forestry Commission, to a wildfire training in Denver, flying
# 29 December; she would like a nonstop; her supervisor, Paul Whitaker, approved the trip on 4 December.
RECORD = trip("Sofia Ramirez", "Fire Management Officer", "Georgia Forestry Commission", "ATL", "DEN", "2026-12-29",
              "Wildfire incident command training in Denver", "TRAINING", prefers_nonstop=True,
              approvals=[approval("Paul Whitaker", "Chief Ranger", "IMMEDIATE_SUPERVISOR", "TRIP", "2026-12-04", "Approved.")])
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
