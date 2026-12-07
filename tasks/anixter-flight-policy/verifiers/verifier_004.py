"""Use case 004 of anixter-flight-policy: a later return for a cheaper fare, against the extra hotel and meals."""

from booking import approval, check_answer, expected, trip

# What the forwarded email says: Sofia Lindqvist, Boston to Denver for training Monday February 8 to Thursday
# February 11; flying back Saturday February 13 is cheaper; her manager Greg Olsen approved the Saturday return in
# writing; the two extra nights' hotel and meals come to $330.
RECORD = trip("Sofia Lindqvist", "Technical Sales Specialist", "Sales Manager, New England", "BOS", "DEN",
              "2027-02-08", "2026-12-04", "Security-products technical training in Denver", "TRAINING", "ECONOMY",
              return_date="2027-02-13", business_return_date="2027-02-11", extra_days="LATER_RETURN_FOR_FARE",
              extra_days_cost_cents=33000,
              approvals=[approval("Greg Olsen", "Sales Manager, New England", "Regional Vice President, East",
                                  "LATER_RETURN", "2026-12-03")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
