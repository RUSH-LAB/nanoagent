"""Use case 010 of triage-heavy-hitters: the line is one request in twenty, and the hotspot carries 4.9% with most of the 5xx, high traffic from 5% of requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("010", 5)


def check(run):
    return check_hotspot(run, EXPECTED)
