"""Use case 003 of un-staff-air-travel-audit: business is entitled on the 940-minute nonstop, but the request went in 20 days ahead."""

from audit import check_answer, dated, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("staff_below_asg", "official_business", "NBO", "JFK", dated("+17d"), dated("-3d"), dated("+0d"), ["A4 52"], "business")
EXPECTED = expected("003", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
