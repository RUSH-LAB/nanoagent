"""Use case 003 of caltrans-flight-policy: the cheapest flight lands too late for the hearing."""

from booking import check_answer, expected, trip

# What the message says: Tomas Reyes, District 7 (Los Angeles), flies Los Angeles to San Francisco the morning of
# December 8 for a 9:30 hearing in Oakland, about 45 minutes from SFO: he has to land by 08:45.
RECORD = trip("003", "Tomas Reyes", "Right of Way Agent", "Caltrans District 7 office, Los Angeles, CA",
              "Los Angeles, CA", "LAX", "SFO", "California", "2026-12-08", "2026-11-23",
              "Eminent domain hearing in Oakland, 09:30", "HEARING", must_arrive_by="2026-12-08 08:45")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
