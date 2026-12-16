"""Use case 007 of triage-heavy-hitters: the export endpoint leads only when its 501 and 599 responses count, high traffic from 10% of requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("007", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
