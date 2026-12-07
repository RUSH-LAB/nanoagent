"""Use case 001 of caltrans-flight-policy: out of state, a non-refundable fare below the contract fare."""

from booking import check_answer, dated, expected, trip

# What the message says: Marisol Ortega, District 7 (Los Angeles), flies Los Angeles to Denver 17 days after the booking day for a
# conference starting the next morning; the out-of-state request has been approved.
RECORD = trip("001", "Marisol Ortega", "Transportation Engineer (Civil)", "Caltrans District 7 office, Los Angeles, CA",
              "Los Angeles, CA", "LAX", "DEN", "Colorado", dated('+17d'), dated('+0d'),
              "Western States bridge preservation conference, Denver, from " + dated('+18d'), "CONFERENCE",
              out_of_state="APPROVED")
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
