"""Use case 005 of un-staff-air-travel-audit: the Istanbul connection is 239 minutes slower than the nonstop, still under four hours, and the cheapest allowed."""

from audit import check_answer, dated, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("staff_below_asg", "official_business", "GVA", "AMM", dated("+19d>work"), dated("-11d>work"), dated("-3d>work"), ["TK 1922", "TK 812"], "economy")
EXPECTED = expected("005", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
