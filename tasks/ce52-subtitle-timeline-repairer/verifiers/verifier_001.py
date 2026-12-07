"""Use case 001 of ce52-subtitle-timeline-repairer: shift 1.5 s later into a 30-second clip, 100 ms gap."""

from srt import check_result, expected

EXPECTED = expected("001", "episode3_clip.srt", offset_ms=1500, duration_ms=30000, gap_ms=100)


def check(run):
    return check_result(run, EXPECTED)
