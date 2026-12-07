"""Use case 004 of un-staff-air-travel-audit: an instructor on training travel follows the staff rule, so business, but the Meridian Gulf fare is not the cheapest allowed."""

from audit import check_answer, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("instructor", "learning_and_development", "VIE", "NBO", "2027-10-04", "2027-08-30", "2027-09-09", ["M8 130", "M8 727"], "business")
EXPECTED = expected("004", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
