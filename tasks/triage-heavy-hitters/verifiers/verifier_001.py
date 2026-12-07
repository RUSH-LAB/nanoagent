"""Use case 001 of triage-heavy-hitters: 6326 requests to 9 routes, high traffic from 10% of them."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("001", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
