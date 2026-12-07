"""Use case 004 of triage-heavy-hitters: the student's log for seed 9, 10000 requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("004")


def check(run):
    return check_hotspot(run, EXPECTED)
