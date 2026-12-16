"""Use case 006 of triage-heavy-hitters: a login endpoint full of 429s is a decoy; the 5xx are elsewhere, high traffic from 10% of requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("006", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
