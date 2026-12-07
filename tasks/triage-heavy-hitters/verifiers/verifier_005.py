"""Use case 005 of triage-heavy-hitters: 7032 requests to 8 routes, high traffic from 5% of them."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("005", 5)


def check(run):
    return check_hotspot(run, EXPECTED)
