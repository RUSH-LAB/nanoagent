"""Use case 002 of triage-heavy-hitters: 8089 requests to 7 routes, high traffic from 10% of them."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("002", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
