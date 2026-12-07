"""Use case 003 of triage-heavy-hitters: the student's log for seed 4, 5000 requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("003", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
