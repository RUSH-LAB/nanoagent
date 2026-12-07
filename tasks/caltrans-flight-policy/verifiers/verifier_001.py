"""Use case 001 of caltrans-flight-policy: out of state, a non-refundable fare below the contract fare."""

from booking import check_answer, expected, trip

# What the message says: Marisol Ortega, District 7 (Los Angeles), flies Los Angeles to Denver on December 10 for a
# conference starting the next morning; the out-of-state request has been approved.
RECORD = trip("001", "Marisol Ortega", "Transportation Engineer (Civil)", "Caltrans District 7 office, Los Angeles, CA",
              "Los Angeles, CA", "LAX", "DEN", "Colorado", "2026-12-10", "2026-11-23",
              "Western States bridge preservation conference, Denver, from December 11", "CONFERENCE",
              out_of_state="APPROVED")
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
