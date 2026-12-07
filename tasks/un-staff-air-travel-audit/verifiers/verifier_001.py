"""Use case 001 of un-staff-air-travel-audit: a 121-minute connection counts as 120, so 659 minutes and economy."""

from audit import check_answer, dated, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("staff_below_asg", "official_business", "ADD", "GVA", dated("+26d>work"), dated("-4d>work"), dated("+6d>work"), ["TK 677", "TK 1917"], "business")
EXPECTED = expected("001", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
