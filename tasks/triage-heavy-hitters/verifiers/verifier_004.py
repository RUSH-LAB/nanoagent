"""Use case 004 of triage-heavy-hitters: the log of seed 9 (10000 requests), with 2xx search requests moved to
/api/profile so the hotspot carries exactly 10% of them."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("004", 10)


def check(run):
    return check_hotspot(run, EXPECTED)
