"""Use case 005 of triage-heavy-hitters: the student's log for seed 5, 7000 requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("005")


def check(run):
    return check_hotspot(run, EXPECTED)
