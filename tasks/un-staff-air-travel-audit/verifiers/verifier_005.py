"""Use case 005 of un-staff-air-travel-audit: the Istanbul connection is 239 minutes slower than the nonstop, still under four hours, and the cheapest allowed."""

from audit import check_answer, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("staff_below_asg", "official_business", "GVA", "AMM", "2027-05-24", "2027-04-24", "2027-05-04", ["T6 1922", "T6 812"], "economy")
EXPECTED = expected("005", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
