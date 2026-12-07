"""Use case 002 of un-staff-air-travel-audit: a 721-minute night in Doha splits the journey into two short parts."""

from audit import check_answer, dated, expected, scenario

# What the message says, as the facts the rules read.
FACTS = scenario("staff_below_asg", "official_business", "GVA", "MGQ", dated("+19d"), dated("-10d"), dated("-2d"), ["QR 96", "QR 1371"], "business")
EXPECTED = expected("002", FACTS)


def check(run):
    return check_answer(run, EXPECTED)
