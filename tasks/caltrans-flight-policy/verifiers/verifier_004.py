"""Use case 004 of caltrans-flight-policy: the cheapest fare is a connection that adds hours over the nonstop."""

from booking import check_answer, dated, expected, trip

# What the message says: Teresa Morales, District 7 (Los Angeles), flies Los Angeles to Seattle 16 days after the booking day for a
# workshop the next morning; the out-of-state request has been approved. She says nothing about connections.
RECORD = trip("004", "Teresa Morales", "Senior Transportation Planner", "Caltrans District 7 office, Los Angeles, CA",
              "Los Angeles, CA", "LAX", "SEA", "Washington", dated('+16d'), dated('+0d'),
              "Ferry systems workshop, Seattle, " + dated('+17d'), "TRAINING", out_of_state="APPROVED")
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
