"""Use case 004 of un-staff-air-travel-audit: an instructor on training travel follows the staff rule, so business, but the Emirates fare is not the cheapest allowed."""

from audit import check_answer, dated, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("instructor", "learning_and_development", "VIE", "NBO", dated("+24d>work"), dated("-11d>work"), dated("-3d>work"), ["EK 128", "EK 719"], "business")
EXPECTED = expected("004", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
