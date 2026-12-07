"""Use case 001 of un-staff-air-travel-audit: a 121-minute connection counts as 120, so 659 minutes and economy."""

from audit import check_answer, dated, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("staff_below_asg", "official_business", "ADD", "GVA", dated("+26d"), dated("-2d"), dated("+6d"), ["T6 702", "T6 1919"], "business")
EXPECTED = expected("001", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
