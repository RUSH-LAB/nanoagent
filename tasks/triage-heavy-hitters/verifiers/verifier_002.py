"""Use case 002 of triage-heavy-hitters: the student's log for seed 16, 8000 requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("002", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
