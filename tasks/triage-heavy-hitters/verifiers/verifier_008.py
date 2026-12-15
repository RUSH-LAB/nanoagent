"""Use case 008 of triage-heavy-hitters: the hotspot carries exactly 10% of the requests, high traffic from 10% of requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("008", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
