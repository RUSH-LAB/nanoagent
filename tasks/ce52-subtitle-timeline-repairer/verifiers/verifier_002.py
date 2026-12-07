"""Use case 002 of ce52-subtitle-timeline-repairer: shift 2.5 s earlier after trimming, a 1-minute video, 80 ms gap."""

from srt import check_result, expected

EXPECTED = expected("002", "sourdough.srt", offset_ms=-2500, duration_ms=60000, gap_ms=80)


def check(run):
    return check_result(run, EXPECTED)
