"""Use case 009 of triage-heavy-hitters: the line is 15%, and the hotspot carries between 10% and 15%, high traffic from 15% of requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("009", 15)


def check(run):
    return check_hotspot(run, EXPECTED)
