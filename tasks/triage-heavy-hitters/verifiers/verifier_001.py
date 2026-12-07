"""Use case 001 of triage-heavy-hitters: the student's log for seed 14, 6000 requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("001", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
