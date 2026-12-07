"""Use case 003 of anixter-flight-policy: business class to Canada, signed off by a Vice President under the CFO."""

from booking import approval, check_answer, expected, trip

# What the message says: Nora Feld, a director in the New York (US) company, business class from JFK to Vancouver
# on February 3 for integration planning at the branch; Paul Brandt, VP of Treasury, who reports to the CFO, has
# already approved business class in writing.
RECORD = trip("Nora Feld", "Director, Canadian Integration", "Vice President, Corporate Development", "JFK", "YVR",
              "2027-02-03", "2027-01-22", "Integration planning at the Vancouver branch", "INTERNAL_MEETING",
              "BUSINESS",
              approvals=[approval("Paul Brandt", "Vice President, Treasury", "Chief Financial Officer", "BUSINESS_CABIN",
                                  "2027-01-20")])
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
