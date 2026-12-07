"""Use case 004 of uc-g28-flight-policy, ochre-bracken: an unused nonrefundable Delta ticket from a canceled trip."""

from booking import check_answer, expected, trip, unused

# The trip as the message describes it, what the traveller asks for, and whether a federal award pays.
EXPECTED = expected("004", trip("Dr. Mina Castellanos", "Associate Professor of Chemistry", "UC Davis", "SFO", "ATL", "2027-01-20",
              "public-health workshop", "campus general funds",
              unused_tickets=[unused("Delta Air Lines", 39000, "University trip to Atlanta in November 2026, canceled when the organizer called off the meeting")]),
         "coach", False)


def check(run):
    return check_answer(run, EXPECTED)
