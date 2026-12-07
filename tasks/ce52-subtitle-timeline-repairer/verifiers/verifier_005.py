"""Use case 005 of ce52-subtitle-timeline-repairer: no shift, a 20-second video, half a second between captions."""

from srt import check_result, expected

EXPECTED = expected("005", "preshow_announcement.srt", offset_ms=0, duration_ms=20000, gap_ms=500)


def check(run):
    return check_result(run, EXPECTED)
