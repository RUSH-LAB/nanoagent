"""Use case 002 of caltrans-flight-policy: in state, another airline's non-refundable fare below the contract fare."""

from booking import check_answer, expected, trip

# What the message says: Jasmine Patel, District 7 (Los Angeles), flies Los Angeles to San Francisco on December 10
# for a toll bridge program meeting in Oakland the next morning.
RECORD = trip("002", "Jasmine Patel", "Transportation Engineer (Civil)", "Caltrans District 7 office, Los Angeles, CA",
              "Los Angeles, CA", "LAX", "SFO", "California", "2026-12-10", "2026-11-23",
              "Toll bridge program meeting, Oakland, December 11", "MEETING")
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
