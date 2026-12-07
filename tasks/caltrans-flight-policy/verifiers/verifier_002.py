"""Use case 002 of caltrans-flight-policy: in state, another airline's non-refundable fare below the contract fare."""

from booking import check_answer, dated, expected, trip

# What the message says: Jasmine Patel, District 7 (Los Angeles), flies Los Angeles to San Francisco 17 days after
# the booking day for a toll bridge program meeting in Oakland the next morning.
RECORD = trip("002", "Jasmine Patel", "Transportation Engineer (Civil)", "Caltrans District 7 office, Los Angeles, CA",
              "Los Angeles, CA", "LAX", "SFO", "California", dated('+17d'), dated('+0d'),
              "Toll bridge program meeting, Oakland, " + dated('+18d'), "MEETING")
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
