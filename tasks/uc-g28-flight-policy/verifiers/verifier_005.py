"""Use case 005 of uc-g28-flight-policy, nimbus-reed: business signed off by a dean who holds no written delegation from the Chancellor."""

from booking import check_answer, expected, signed, trip

# The trip as the message describes it, what the traveller asks for, and whether a federal award pays.
EXPECTED = expected("005", trip("Dr. Ben Okoro", "Professor of Materials Science", "UC Riverside", "SFO", "ICN", "2027-02-02",
              "keynote at a materials conference", "campus general funds", authorizations=[
                  signed("CABIN_ABOVE_COACH", "Dean Karin Paulsen", "DEAN", "2026-12-03",
                         "Business class for Dr. Okoro's flight to Seoul on February 2, 2027")]),
         "business", False)


def check(run):
    return check_answer(run, EXPECTED)
