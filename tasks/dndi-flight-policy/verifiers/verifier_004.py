"""Use case 004 of dndi-flight-policy: business class allowed and approved, but the cheapest business ticket is above EUR 5,000."""

from booking import check_answer, expected, trip

# What the message says: Thandiwe Nkosi, a consultant, business class from Johannesburg to London on 15 March 2027
# for meetings with the UK funding partners on the afternoon of the 16th; the Executive Director approved business
# class and the Head of Financial Control approved the air cost.
RECORD = trip("Thandiwe Nkosi", "Consultant, health economics", "CONSULTANT", "JNB", "JNB", "LHR", "2027-03-15",
              "Meetings with the UK funding partners", "2027-03-16", "BUSINESS",
              sign_offs=[("EXECUTIVE_DIRECTOR", "BUSINESS_CLASS"), ("FINANCIAL_CONTROL_HEAD", "AIR_COST")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
