"""Use case 001 of un-staff-air-travel-audit: a 121-minute connection counts as 120, so 659 minutes and economy."""

from audit import check_answer, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("staff_below_asg", "official_business", "ADD", "GVA", "2027-11-08", "2027-10-11", "2027-10-19", ["T6 702", "T6 1919"], "business")
EXPECTED = expected("001", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
