"""Use case 003 of triage-heavy-hitters: 5033 requests to 8 routes, high traffic from 10% of them."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("003", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
