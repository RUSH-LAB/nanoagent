"""Use case 004 of caltrans-flight-policy: the cheapest fare is a connection that adds hours over the nonstop."""

from booking import check_answer, expected, trip

# What the message says: Teresa Morales, District 7 (Los Angeles), flies Los Angeles to Seattle on December 9 for a
# workshop the next morning; the out-of-state request has been approved. She says nothing about connections.
RECORD = trip("004", "Teresa Morales", "Senior Transportation Planner", "Caltrans District 7 office, Los Angeles, CA",
              "Los Angeles, CA", "LAX", "SEA", "Washington", "2026-12-09", "2026-11-23",
              "Ferry systems workshop, Seattle, December 10", "TRAINING", out_of_state="APPROVED")
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
