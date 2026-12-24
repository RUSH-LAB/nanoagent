"""Use case 004 of triage-heavy-hitters: 10536 requests to 8 routes, high traffic from 10% of them."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("004", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
